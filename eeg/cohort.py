"""Çok katılımcılı motor imgeleme modeli. Oturum bazında etiketsiz, nedensel hizalama."""
import json
from dataclasses import dataclass
from hashlib import sha256

import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix

from eeg import ROOT, DIRECTIONS, THRESHOLD, BANDS, covariances, features, spectral
from train import load_session, CHANNELS, DIGESTS

SUBJECTS = tuple(f"A{i:02d}" for i in range(1, 10))
OUT = ROOT / "cohort"
FS = 250
# Yalnızca eğitimde sağ ve sol hemisferleri değiştir. Orta hat sabit kalır.
MIRROR = [0, 5, 4, 3, 2, 1, 12, 11, 10, 9, 8, 7, 6, 17, 16, 15, 14, 13, 20, 19, 18, 21]
SWAP = np.array([1, 0, 2, 3])


@dataclass
class Recording:
    name: str
    c: np.ndarray
    y: np.ndarray
    bad: np.ndarray


def recording(name):
    key = sha256((DIGESTS[name] + repr(BANDS) + "cov-v1").encode()).hexdigest()[:16]
    path = ROOT / "data" / f"{name}-{key}.npz"
    if not path.exists():
        x, y, bad = load_session(name)
        if x.shape != (288, 22, 750) or not np.all(np.bincount(y) == 72):
            raise ValueError(f"{name} beklenmeyen oturum yapısı")
        c = covariances(x, FS)
        np.savez(path, c=c, y=y, bad=bad)
    with np.load(path) as d:
        return Recording(name, d["c"], d["y"], d["bad"])


def whiten(c):
    return spectral(c, lambda w: w ** -0.5)


def mirror_features():
    # Aynalanmış simetrik matrisin üst üçgenini doğrudan sütunlardan al.
    i, j = np.triu_indices(len(CHANNELS))
    indices = np.empty((len(CHANNELS), len(CHANNELS)), int)
    indices[i, j] = indices[j, i] = np.arange(len(i))
    order = indices[MIRROR][:, MIRROR][i, j]
    return np.concatenate([order + b*len(i) for b in range(len(BANDS))])


def prepare(r):
    c = r.c[~r.bad]
    center = c.mean(axis=0)
    return r.name, center, features(c, whiten(center)), r.y[~r.bad]


def fit_group(prepared):
    names, centers, arrays, targets = zip(*prepared)
    x, y = np.concatenate(arrays), np.concatenate(targets)
    mirrored = x[:, mirror_features()]
    clf = LogisticRegression(C=0.015, class_weight="balanced", max_iter=500)
    clf.fit(np.vstack((x, mirrored)), np.concatenate((y, SWAP[y])))
    return dict(clf=clf, prior=np.mean(centers, axis=0), sessions=names, trials=len(y),
                labels=DIRECTIONS, fs=FS, channels=tuple(CHANNELS), bands=BANDS,
                prior_weight=2.0, method="online-ea-v1")


class Decoder:
    """Her yeni kullanıcı/oturum için yeni bir Decoder oluşturun."""
    def __init__(self, model):
        self.model = model
        self.count = model["prior_weight"]
        self.total = model["prior"] * self.count

    def from_cov(self, cov):
        if (cov.ndim != 4 or cov.shape[1:] != self.total.shape or len(cov) < 1
                or not np.isfinite(cov).all()):
            raise ValueError("Geçersiz kovaryans dizisi")
        # i numaralı kararda yalnızca önceki pencerelerin ortalaması kullanılır.
        sums = np.cumsum(np.concatenate((self.total[None], cov)), axis=0)
        refs = sums[:-1] / (self.count + np.arange(len(cov)))[:, None, None, None]
        probs = self.model["clf"].predict_proba(features(cov, whiten(refs)))
        self.total = sums[-1].copy()
        self.count += len(cov)
        return probs

    def predict(self, x, fs, channels):
        if fs != self.model["fs"] or tuple(channels) != self.model["channels"]:
            raise ValueError("Örnekleme hızı veya EEG kanal sırası uyuşmuyor.")
        return self.from_cov(covariances(x, fs))


def stats(y, p):
    raw = p.argmax(axis=1)
    match = raw == y
    active = p.max(axis=1) >= THRESHOLD
    return dict(trials=len(y), correct=int(match.sum()), accuracy=float(match.mean()),
                accepted_correct=int((active & match).sum()), wrong_moves=int((active & ~match).sum()),
                stopped=int((~active).sum()), confusion=confusion_matrix(y, raw, labels=range(4)).tolist())


def train_all():
    OUT.mkdir(exist_ok=True)
    runs = {name: recording(name) for name in sorted(DIGESTS)}
    prepared = {name: prepare(r) for name, r in runs.items()}
    old = joblib.load(ROOT / "demo/model.joblib")
    single = fit_group([prepared["A01T"]])
    rows, predictions = {}, {}
    for subject in SUBJECTS:
        train = [p for name, p in prepared.items() if name[:3] != subject]
        fold = fit_group(train)
        if len(fold["sessions"]) != 16 or any(s[:3] == subject for s in fold["sessions"]):
            raise ValueError("Katılımcı eğitim ve testte aynı anda yer alamaz.")
        for day in ("T", "E"):
            r = runs[subject + day]
            scores = Decoder(fold).from_cov(r.c)
            baseline = old["clf"].predict_proba(features(r.c, old["ref"]))
            aligned_single = Decoder(single).from_cov(r.c)
            fixed = fold["clf"].predict_proba(features(r.c, whiten(fold["prior"])))
            values = dict(group=scores, fixed=fixed, old=baseline, aligned_single=aligned_single)
            rows[r.name] = dict(sessions=fold["sessions"], train_trials=fold["trials"],
                                **{k: stats(r.y, v) for k,v in values.items()
                                   if subject != "A01" or k in ("group", "fixed") or day == "E"})
            predictions[r.name] = dict(truth=r.y, **values)
            print(r.name, " ".join(f"{k} {v['accuracy']:.2%}" for k, v in rows[r.name].items()
                                  if isinstance(v, dict)), flush=True)
    def combine(names, method):
        y = np.concatenate([predictions[n]["truth"] for n in names])
        p = np.concatenate([predictions[n][method] for n in names])
        return stats(y, p)

    paired = [s + "E" for s in SUBJECTS[1:]]
    all_names = sorted(runs)
    final = fit_group(list(prepared.values()))
    report = dict(labels=DIRECTIONS, threshold=THRESHOLD, final_sessions=final["sessions"],
                  final_trials=final["trials"], total_trials=sum(len(r.y) for r in runs.values()),
                  paired_sessions=paired,
                  paired={m: combine(paired, m) for m in ("old", "aligned_single", "fixed", "group")},
                  loso=combine(all_names, "group"), sessions=rows)
    joblib.dump(final, OUT / "model.joblib")
    (OUT / "metrics.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
    np.savez_compressed(OUT / "predictions.npz", sessions=all_names,
                        **{k:np.stack([predictions[n][k] for n in all_names])
                           for k in ("truth", "old", "group", "fixed", "aligned_single")})
    print("Eğitim", final["trials"], "Test", report["loso"], "Ortak test", report["paired"])


if __name__ == "__main__":
    train_all()
    from panel import build
    build()
