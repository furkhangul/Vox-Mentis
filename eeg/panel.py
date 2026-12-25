"""Tek dosyalık panel. Dokuz kişilik modelin eğitim skorları gösterilmez."""
import json
import numpy as np
from eeg import ROOT, THRESHOLD, DIRECTIONS, REST
from bridge import describe


def build():
    sessions = []
    for prefix in ("", "transfer_"):
        with np.load(ROOT / "demo" / (prefix + "predictions.npz")) as d:
            sessions.append(dict(y=d["truth"].tolist(), scores=d["scores"].tolist()))
    path = ROOT / "cohort" / "predictions.npz"
    paired = []
    if path.exists():
        with np.load(path) as d:
            for i, name in enumerate(d["sessions"]):
                if not name.endswith("E") or name == "A01E":
                    continue
                paired.append(dict(name=str(name[:3]), y=d["truth"][i].tolist(),
                                   old=d["old"][i].tolist(), group=d["group"][i].tolist()))
    html = (ROOT / "panel.template").read_text()
    html = html.replace("__DATA__", json.dumps(sessions)).replace("__LIMIT__", str(round(100*THRESHOLD)))
    html = html.replace("__COMMANDS__", json.dumps([describe(d) for d in DIRECTIONS + (REST,)]))
    html = html.replace("__PAIRED__", json.dumps(paired, separators=(",", ":")))
    (ROOT / "HandPilot.html").write_text(html)


if __name__ == "__main__":
    build()
