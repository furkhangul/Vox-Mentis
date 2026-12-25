"""HandPilot Car • Yalnızca çevrimdışı değerlendirme ve ekranda tahmin."""
import json
from pathlib import Path

import joblib
import numpy as np
from scipy.signal import butter, sosfiltfilt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix

ROOT = Path(__file__).resolve().parent
DIRECTIONS = ("SOL", "SAĞ", "İLERİ", "GERİ")
REST = "DUR"
TASKS = ("Sol el", "Sağ el", "İki ayak", "Dil", "Dinlen")
SECONDS = 3
THRESHOLD = 0.75
BANDS = ((8, 12), (12, 16), (16, 22), (22, 30), (8, 30))


def covariances(x, fs):
    """x[deneme, kanal, zaman]. Her pencere tek başına süzülür."""
    x = np.asarray(x, dtype=float)
    if (x.ndim != 3 or x.shape[1] < 2 or fs < 100 or x.shape[2] != fs * SECONDS
            or not np.isfinite(x).all() or (np.ptp(x, axis=-1) == 0).any()):
        raise ValueError("Sinyal boyutunu, örnekleme hızını ve sabit kanalları kontrol et.")
    result = []
    for lo, hi in BANDS:
        sos = butter(4, [lo, hi], btype="bandpass", fs=fs, output="sos")
        z = sosfiltfilt(sos, x, axis=-1)
        trim = round(0.2 * fs)
        z = z[..., trim:-trim]
        z -= z.mean(axis=-1, keepdims=True)
        c = z @ z.transpose(0, 2, 1)
        trace = np.trace(c, axis1=1, axis2=2)[:, None, None]
        if (trace <= 0).any():
            raise ValueError("Geçersiz sinyal enerjisi")
        result.append(0.99 * c / trace + 0.01 * np.eye(x.shape[1]) / x.shape[1])
    return np.stack(result, axis=1)


def spectral(c, function):
    w, v = np.linalg.eigh(c)
    return (v * function(np.maximum(w, 1e-12))[..., None, :]) @ v.swapaxes(-1, -2)


def features(c, reference):
    """Bant başına beyazlatılmış kovaryansın matris logaritması."""
    tangent = spectral(reference @ c @ reference, np.log)
    i, j = np.triu_indices(c.shape[-1])
    return (tangent[..., i, j] * np.where(i == j, 1, np.sqrt(2))).reshape(len(c), -1)


def fit(x, y, fs, channels, labels):
    if len(channels) != x.shape[1] or set(y) != set(range(len(labels))):
        raise ValueError("Kanal sayısı ya da sınıflar uyuşmuyor.")
    cov = covariances(x, fs)
    ref = spectral(cov.mean(axis=0), lambda w: w ** -0.5)
    clf = LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced")
    clf.fit(features(cov, ref), y)
    return dict(fs=fs, channels=tuple(channels), labels=tuple(labels), ref=ref, clf=clf)


def predict(model, x):
    cov = covariances(x, model["fs"])
    return model["clf"].predict_proba(features(cov, model["ref"]))


def decide(p, labels, threshold=THRESHOLD):
    p = np.asarray(p)
    if (p.shape != (len(labels),) or not np.isfinite(p).all()
            or (p < 0).any() or not np.isclose(p.sum(), 1) or p.max() < threshold):
        return REST
    return labels[p.argmax()]


def evaluate(model, x, y, folder, prefix=""):
    labels = model["labels"]
    probs = predict(model, x)
    raw = probs.argmax(axis=1)
    commands = np.array([decide(p, labels) for p in probs])
    truth = np.array(labels)[y]
    active = commands != REST
    report = dict(labels=labels, trials=len(y), accuracy=accuracy_score(y, raw),
                  balanced_accuracy=balanced_accuracy_score(y, raw),
                  confusion_true_by_predicted=confusion_matrix(y, raw, labels=range(len(labels))).tolist(),
                  threshold=THRESHOLD, accepted=int(active.sum()),
                  accepted_correct=int(((commands == truth) & active).sum()),
                  stopped=int((~active).sum()))
    if REST in labels:
        idle = truth == REST
        report.update(idle_trials=int(idle.sum()), false_moves=int((active & idle).sum()))
    folder.mkdir(parents=True, exist_ok=True)
    if not prefix:
        joblib.dump(model, folder / "model.joblib")
    summary = json.dumps(report, ensure_ascii=False, indent=2)
    (folder / (prefix + "metrics.json")).write_text(summary + "\n")
    print(summary)
    return probs, report
