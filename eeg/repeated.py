"""Tekrar etkisinin çevrimdışı analizi. Gruplar gerçek etiketlere göre sonradan kurulur."""
import json
import numpy as np
from scipy.special import softmax
from eeg import ROOT
from transfer import OUT, PEOPLE


def pool(probabilities):
    p = np.asarray(probabilities)
    if p.shape[-1] != 4 or p.ndim < 2 or not np.isfinite(p).all() or (p < 0).any():
        raise ValueError("Geçersiz skorlar")
    return softmax(np.log(np.maximum(p, 1e-30)).mean(axis=-2), axis=-1)


def simulate(y, p, k):
    if k == 1:
        return y, p
    labels, scores = [], []
    for label in range(4):
        subset = p[y == label]
        size = len(subset)//k
        scores.append(pool(subset[:size*k].reshape(size,k,4)))
        labels.extend([label]*size)
    return np.asarray(labels), np.concatenate(scores)


def measurements(y,p):
    correct = p.argmax(axis=1) == y
    accepted = p.max(axis=1) >= .75
    return [len(y), int(correct.sum()), int(accepted.sum()), int((accepted & correct).sum())]


def build():
    report = {}
    with np.load(OUT / "predictions.npz") as source:
        d = dict(source)
    for mode, days in (("group","TE"),("day2","E"),("calibrated","E")):
        method = "calibrated" if mode == "calibrated" else "group"
        for k in (1,2,3,4,5):
            rows = {}
            for pid in PEOPLE:
                parts = [simulate(d[pid+day+"_y"], d[pid+day+"_"+method], k) for day in days]
                rows[pid] = measurements(*(np.concatenate(v) for v in zip(*parts)))
            report[mode+str(k)] = rows
            n,correct,active,hits = np.sum(list(rows.values()), axis=0)
            print(mode,k,n,correct,round(100*correct/n,2),active,hits)
    (OUT/"repeated.json").write_text(json.dumps(report,indent=2)+"\n")
    template = (ROOT/"report.template").read_text()
    (ROOT/"VoxMentis.html").write_text(template.replace("__RESULTS__",json.dumps(report)))


if __name__ == "__main__":
    build()
