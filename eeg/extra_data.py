"""ZJU-MI-EEG MI4 ve PhysioNet EEGMMIDB. Yalnızca motor imgeleme kullanılır."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import hashlib
import re
import subprocess

import numpy as np
from scipy.io import loadmat

from cohort import Recording, CHANNELS
from eeg import ROOT, covariances, BANDS

DATA = ROOT / "data"
HASHES = json.loads((ROOT / "extra-sha256.json").read_text())
BASE = {
    "zju": "https://huggingface.co/datasets/Jiaheng-Wang/ZJU-MI-EEG/resolve/e60d6a740395cdedb18a621b8457aaf29f54037c/",
    "physio": "https://physionet-open.s3.amazonaws.com/eegmmidb/1.0.0/",
}
ZJU = [f"Z{i:02d}" for i in range(1, 16)]
PHYSIO = [f"P{i:03d}" for i in range(1, 110)]
# MAT kodları 3=dil, 4=ayak. Bizim sınıf sıramız sol, sağ, ayak, dil.
LABEL_MAP = np.array([0, 1, 3, 2])


def paths(person):
    if person in ZJU:
        folder = f"MI4/sub-{person[1:]}"
        return "zju", [f"{folder}/s{d}_{part}.mat" for d in (1, 2)
                        for part in ("calibration", "feedback")]
    if person not in PHYSIO:
        raise ValueError(person)
    s = "S" + person[1:]
    return "physio", [f"{s}/{s}R{r}.edf" for r in ("04", "08", "12")]


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(source, name, download=False):
    path = DATA / source / name
    if not path.exists() and download:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".download")
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "300",
                        BASE[source]+name, "-o", str(temp)], check=True)
        if digest(temp) != HASHES[source][name]:
            raise ValueError(f"İndirme doğrulanamadı: {temp}")
        temp.replace(path)
    if digest(path) != HASHES[source][name]:
        raise ValueError(f"Dosya doğrulanamadı: {path}")
    return path


def channel_ids(labels):
    normalized = [s.upper().strip().rstrip(".") for s in labels]
    if len(normalized) != len(set(normalized)):
        raise ValueError("Tekrarlanan kanal")
    return [normalized.index(c.upper()) for c in CHANNELS]


def zju_run(path):
    montage = verify("zju", "MI4/62channels_gNautilus.ced")
    picks = channel_ids([line.split()[1] for line in montage.read_text().splitlines()[1:] if line.strip()])
    labels = loadmat(path, variable_names=["labels"])["labels"].ravel().astype(int)
    if not np.array_equal(np.bincount(labels)[1:], np.repeat(len(labels)//4, 4)):
        raise ValueError(f"MI4 etiketleri beklenenden farklı: {path}")
    # Sabit sürümde sıkıştırılmamış MAT v5, ilk dizi float32 (62,1280,N).
    with path.open("rb") as f:
        header = f.read(200)
    if (header[184:192] != b'EEG_data' or header[126:128] != b'IM' or
            tuple(np.frombuffer(header[160:172], dtype="<i4")) != (62, 1280, len(labels)) or
            tuple(np.frombuffer(header[192:200], dtype="<i4")) != (7, len(labels)*62*1280*4)):
        raise ValueError(f"Beklenmeyen MAT başlığı: {path}")
    raw = np.memmap(path, dtype="<f4", offset=200, mode="r", shape=(len(labels), 1280, 62))
    # İşaretten önce 1 s, ardından 0,5–3,5 s aralığını al.
    for i in range(0, len(labels), 16):
        yield raw[i:i+16,384:1152,:][:,:,picks].transpose(0,2,1), LABEL_MAP[labels[i:i+16]-1]


def physio_run(path):
    """Sadece bu sürümün 64 EEG + bir EDF+ olay kanallı 1 saniyelik blokları."""
    buf = path.read_bytes()
    offset, blocks, seconds, n = (int(buf[i:min(i+8, 256)]) for i in (184, 236, 244, 252))
    if n != 65 or offset != 16896 or seconds != 1:
        raise ValueError(f"EDF biçimi farklı: {path}")
    def fields(start, width):
        return [buf[256+start*n+i*width:256+start*n+(i+1)*width].decode().strip() for i in range(n)]
    channels = fields(0, 16)
    samples = list(map(int, fields(216, 8)))
    fs = samples[0]
    if (channels[-1] != "EDF Annotations" or fs not in (128,160) or samples[:64] != [fs]*64
            or fields(104, 8)[:-1] != fields(120, 8)[:-1]
            or fields(112, 8)[:-1] != fields(128, 8)[:-1]):
        raise ValueError(f"EDF kanalları veya ölçek farklı: {path}")
    data = np.frombuffer(buf, dtype="<i2", offset=offset).reshape(blocks, sum(samples))
    eeg = data[:, :(64*fs)].reshape(blocks, 64, fs)[:, channel_ids(channels[:64])]
    eeg = eeg.transpose(1, 0, 2).reshape(len(CHANNELS), -1)
    annotations = data[:, (64*fs):].tobytes()
    epochs, y = [], []
    for onset, duration, label in re.findall(rb"\+([0-9.]+)\x15([0-9.]+)\x14T([12])\x14", annotations):
        start = round((float(onset)+0.5)*fs)
        if float(duration) >= 3.5 and start+3*fs <= eeg.shape[1]:
            epochs.append(eeg[:, start:start+3*fs])
            y.append(int(label)-1)
    return np.array(epochs), np.asarray(y, int), fs


def cache_path(person):
    source, files = paths(person)
    key = repr((BANDS, CHANNELS, "extra1", [HASHES[source][f] for f in files]))
    return DATA / "features" / (person+"-"+sha256(key.encode()).hexdigest()[:12]+".npz")


def preprocess(person):
    path = cache_path(person)
    if path.exists():
        return
    source, files = paths(person)
    arrays = {}
    if source == "zju":
        for day in range(2):
            cs, ys = [], []
            for f in files[2*day:2*day+2]:
                for x, y in zju_run(verify(source, f)):
                    cs.append(covariances(x, 256))
                    ys.append(y)
            arrays[f"c{day}"] = np.concatenate(cs)
            arrays[f"y{day}"] = np.concatenate(ys)
            if len(arrays[f"y{day}"]) != 400:
                raise ValueError(f"{person} gün {day+1} eksik sinyal")
    else:
        runs = [physio_run(verify(source, f)) for f in files]
        valid = [(x,y) for x,y,_ in runs if len(y)]
        fs = runs[0][2]
        if any(r[2] != fs for r in runs):
            raise ValueError("Oturumlar arası örnekleme hızı değişti.")
        if valid:
            x, y = (np.concatenate(items) for items in zip(*valid))
            usable = (np.ptp(x.astype(float), axis=2)>0).all(axis=1)
            if usable.sum() >= 30 and len(set(y[usable])) == 2:
                arrays["c0"] = covariances(x[usable], fs)
                arrays["y0"] = y[usable]
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, **arrays)
    tmp.replace(path)
    print(person, [np.bincount(v).tolist() for k,v in arrays.items() if k.startswith("y")], flush=True)


def read(person):
    with np.load(cache_path(person)) as d:
        for i in range(len(d.files)//2):
            y = d[f"y{i}"]
            yield Recording(person+"TE"[i], d[f"c{i}"], y, np.zeros(len(y), dtype=bool))


if __name__ == "__main__":
    todo = [(s, f) for s in BASE for f in HASHES[s] if not (DATA/s/f).exists()]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda pair: verify(*pair, download=True), todo))
    for person in ZJU + PHYSIO:
        preprocess(person)
