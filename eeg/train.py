"""BNCI 001-2014 A01. T gününden öğren, E gününde değerlendir."""
import json
from hashlib import sha256
from urllib.request import urlopen

import numpy as np
from scipy.io import loadmat

from eeg import DIRECTIONS, ROOT, SECONDS, evaluate, fit

DIGESTS = json.loads((ROOT / "bnci-sha256.json").read_text())
CHANNELS = "Fz FC3 FC1 FCz FC2 FC4 C5 C3 C1 Cz C2 C4 C6 CP3 CP1 CPz CP2 CP4 P1 Pz P2 POz".split()


def load_session(name):
    path = ROOT / "data" / "bnci" / (name + ".mat")
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with urlopen("https://bnci-horizon-2020.eu/database/data-sets/001-2014/" + path.name,
                     timeout=90) as response:
            payload = response.read()
        if sha256(payload).hexdigest() != DIGESTS[name]:
            raise ValueError("İndirilen kayıt doğrulanamadı.")
        path.write_bytes(payload)
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Dosya doğrulanamadı: {path}")
    x, y, flags = [], [], []
    for run in loadmat(path, simplify_cells=True)["data"]:
        if not len(run["y"]):
            continue
        fs = run["fs"]
        assert fs == 250 and list(run["classes"]) == ["left hand", "right hand", "feet", "tongue"]
        for start, label, bad in zip(run["trial"], run["y"], run["artifacts"]):
            # MATLAB starts at 1. Cue appears 2 s into each trial.
            t = int(start) - 1 + round(2.5 * fs)
            x.append(run["X"][t:t + SECONDS * fs, :22].T)
            y.append(int(label) - 1)
            flags.append(bool(bad))
    return np.stack(x), np.array(y), np.array(flags)


if __name__ == "__main__":
    x, y, bad = load_session("A01T")
    print(f"Eğitim: {sum(~bad)} deneme, {sum(bad)} işaretli deneme dışarıda.")
    model = fit(x[~bad], y[~bad], 250, CHANNELS, DIRECTIONS)
    for subject, prefix in [("A01E", ""), ("A02E", "transfer_")]:
        print("Test", subject)
        test, truth, flags = load_session(subject)
        probs, report = evaluate(model, test, truth, ROOT / "demo", prefix)
        np.savez_compressed(ROOT / "demo" / (prefix + "predictions.npz"),
                            truth=truth, scores=probs, flags=flags)
    from panel import build
    build()
