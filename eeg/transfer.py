"""Dört sınıfta BNCI + ZJU, yalnız el ayrımında PhysioNet. Etiketsiz çevrimiçi tahmin."""
import json
import numpy as np
from scipy.linalg import solve
from scipy.special import softmax
from cohort import (SUBJECTS, CHANNELS, SWAP, recording, features, whiten,
                    mirror_features, stats)
from eeg import ROOT, DIRECTIONS, covariances, THRESHOLD
from extra_data import ZJU, PHYSIO, read, cache_path

OUT = ROOT / "transfer"
CACHE = ROOT / "data" / "transfer"
PEOPLE = list(SUBJECTS) + ZJU
ORDER = mirror_features()


def sessions(pid):
    if pid in SUBJECTS:
        return [recording(pid+d) for d in "TE"]
    return list(read(pid))


def train_inputs(r):
    c = r.c[~r.bad]
    ref = c.mean(axis=0)
    x = features(c, whiten(ref))
    return x, r.y[~r.bad], ref


def sufficient(runs, k):
    # Bir kişinin iki gününü aynı anda dışarıda bırakmak için toplanabilir istatistikler.
    grams, targets, sizes, priors = [], [], [], []
    for r in runs:
        x, y, ref = train_inputs(r)
        x = x - x.mean(axis=0)
        classes = np.eye(k)[y]
        grams.append(x.T @ x)
        targets.append(x.T @ classes)
        sizes.append(classes.sum(axis=0))
        priors.append(ref)
    return dict(gram=sum(grams), xy=sum(targets), counts=sum(sizes), prior=np.mean(priors, axis=0))


def prepared(pid):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{pid}-v1.npz"
    if not path.exists():
        runs = sessions(pid)
        if not runs:
            return None
        s = sufficient(runs, 2 if pid in PHYSIO else 4)
        np.savez(path, **s)
    with np.load(path) as saved:
        return dict(saved)


def aggregate(people):
    total = None
    used = []
    for pid in people:
        s = prepared(pid)
        if s is None:
            continue
        if total is None:
            total = s
        else:
            for key in total:
                total[key] += s[key]
        used.append(pid)
    return total, used


def discriminant(s, n_people, mirror=True, reg=1.0):
    # Sınıf ortalamaları ve köşegen düzenlileştirmeli ortak sınıf içi kovaryans.
    gram, xy, counts = s["gram"], s["xy"], s["counts"]
    if mirror:
        swap = SWAP[:len(counts)]
        gram = (gram + gram[ORDER][:, ORDER]) / 2
        xy = (xy + xy[ORDER][:, swap]) / 2
        counts = (counts + counts[swap]) / 2
    centers = xy / counts
    within = (gram - centers @ xy.T) / counts.sum()
    # Düşük örnek sayılı sınıflara aşırı uyumu sınırla.
    within.flat[::len(within)+1] += reg * np.trace(within)/len(within)
    weight = solve(within, centers, assume_a="pos")
    bias = -0.5 * (weight * centers).sum(axis=0)
    return dict(weight=weight, bias=bias, prior=s["prior"]/n_people, n=int(counts.sum()))


def combine(primary, hands):
    # İkili yardımcı sınıflandırıcı yalnızca sol/sağ logit farkını değiştirir.
    weights = primary["weight"].copy()
    bias = primary["bias"].copy()
    for value, helper in ((weights, hands["weight"]), (bias, hands["bias"])):
        delta = (helper[...,0]-helper[...,1]) / 2
        value[...,0] += 0.35*delta
        value[...,1] -= 0.35*delta
    return dict(weight=weights, bias=bias, prior=primary["prior"], strength=2.0)


class Online:
    def __init__(self, model):
        self.model = model
        self.count = model["strength"]
        self.total = model["prior"] * self.count
        self.history = np.zeros(len(model["weight"]))

    def score(self, cov):
        if (cov.ndim != 4 or cov.shape[1:] != self.total.shape or not len(cov)
                or not np.isfinite(cov).all()):
            raise ValueError("Geçersiz EEG kovaryansı")
        sums = np.cumsum(np.concatenate([self.total[None], cov]), axis=0)
        counts = self.count + np.arange(len(cov))
        refs = sums[:-1] / counts[:,None,None,None]
        x = features(cov, whiten(refs))
        past = np.cumsum(np.vstack((self.history, x)), axis=0)
        # Önceki denemeleri kullan. Gelecek sinyalleri ve hedef etiketleri kullanılmaz.
        x -= past[:-1] / counts[:,None]
        self.history, self.total = past[-1].copy(), sums[-1].copy()
        self.count += len(cov)
        return x @ self.model["weight"] + self.model["bias"]

    def predict(self, x, fs, channels):
        if tuple(channels) != tuple(CHANNELS) or fs not in (250,256):
            raise ValueError("22 kanallı ortak yerleşim ve 250/256 Hz gerekli")
        return softmax(self.score(covariances(x,fs)), axis=1)


def fit_fold(total, hands, ids, excluded=None):
    if excluded is not None:
        left = prepared(excluded)
        s = {k:total[k]-left[k] for k in total}
    else:
        s = total
    train = [p for p in ids if p != excluded]
    primary = discriminant(s, len(train))
    model = combine(primary, hands)
    model.update(people=train, trials=primary["n"], labels=DIRECTIONS, channels=tuple(CHANNELS),
                 fs=250, method="transfer-v3")
    return model


def calibrated(model, first):
    # Yalnız gün 1 etiketleri ile kişisel ağırlıklar. Gün 2'de test edilir.
    personal = discriminant(sufficient([first], 4), 1, mirror=False, reg=2.0)
    return dict(model, weight=personal["weight"] + 0.45*model["weight"],
                bias=personal["bias"] + 0.45*model["bias"],
                prior=personal["prior"], strength=10.0)


def train_hands():
    # 109 kişinin tek tek büyük kovaryans matrislerini diskte tutma.
    target = CACHE / "hands-v1.npz"
    CACHE.mkdir(exist_ok=True)
    if not target.exists():
        used = []
        helper = None
        for pid in PHYSIO:
            runs = sessions(pid)
            if not runs:
                continue
            s = sufficient(runs, 2)
            if helper is None:
                helper = s
            else:
                for k in helper:
                    helper[k] += s[k]
            used.append(pid)
        classifier = discriminant(helper, len(used))
        np.savez(target, **classifier, people=used)
    with np.load(target) as d:
        return dict(weight=d["weight"], bias=d["bias"], prior=d["prior"],
                    n=int(d["n"]), people=d["people"].tolist())


def save_model(model, hands, path):
    np.savez_compressed(path, **model, hand_people=hands["people"], hand_trials=hands["n"])


def load_model(path=OUT / "model.npz"):
    with np.load(path, allow_pickle=False) as d:
        m = {k: d[k].tolist() if d[k].ndim <= 1 and k != "bias" else d[k] for k in d.files}
    if tuple(m["channels"]) != tuple(CHANNELS) or tuple(m["labels"]) != DIRECTIONS:
        raise ValueError("Model üstverisi eşleşmedi.")
    return m


def benchmark():
    OUT.mkdir(exist_ok=True)
    hands = train_hands()
    total, people = aggregate(PEOPLE)
    assert people == PEOPLE
    with np.load(ROOT / "cohort/predictions.npz") as previous:
        old = dict(zip(previous["sessions"], previous["group"]))
    scores, rows = {}, {}
    for pid in PEOPLE:
        model = fit_fold(total, hands, people, pid)
        assert pid not in model["people"]
        runs = sessions(pid)
        cal = calibrated(model, runs[0])
        for r in runs:
            probs = softmax(Online(model).score(r.c), axis=1)
            results = dict(group=probs)
            if r.name in old:
                results["previous"] = old[r.name]
            if r.name.endswith("E"):
                results["calibrated"] = softmax(Online(cal).score(r.c), axis=1)
            scores[r.name] = dict(y=r.y, **results)
            rows[r.name] = dict(people=model["people"], train_trials=model["trials"],
                                **{k:stats(r.y,p) for k,p in results.items()})
            print(r.name, " ".join(f"{k} {rows[r.name][k]['accuracy']:.1%}" for k in results), flush=True)
    def summary(names):
        y = np.concatenate([scores[n]["y"] for n in names])
        return {k:stats(y, np.concatenate([scores[n][k] for n in names]))
                for k in ("previous", "group", "calibrated") if all(k in scores[n] for n in names)}
    matched = [pid+"E" for pid in SUBJECTS[1:]]
    final = fit_fold(total, hands, people)
    save_model(final, hands, OUT / "model.npz")
    np.savez_compressed(OUT / "predictions.npz", **{f"{n}_{k}":v for n in scores for k,v in scores[n].items()})
    days = [n for n in scores if n.endswith("E")]
    metrics = dict(labels=DIRECTIONS, threshold=THRESHOLD, four_class_people=people, auxiliary_people=hands["people"],
                   training_four=final["trials"], training_two=hands["n"], paired_sessions=matched,
                   paired=summary(matched), bnci=summary([n for n in scores if n.startswith("A")]),
                   zju=summary([n for n in scores if n.startswith("Z")]), both=summary(list(scores)),
                   day2=summary(days), sessions=rows)
    (OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2)+"\n")
    for group in ("paired","bnci","zju","both","day2"):
        print(group,metrics[group])


if __name__ == "__main__":
    benchmark()
