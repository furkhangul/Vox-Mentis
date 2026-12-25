"""LSL üzerinden kullanıcıya özel kayıt, eğitim ve ekranda deneme."""
import argparse
import os
import sys
import time
from pathlib import Path

import joblib
import numpy as np

from bridge import describe
from eeg import DIRECTIONS, REST, ROOT, SECONDS, TASKS, decide, evaluate, fit, predict

LABELS = DIRECTIONS + (REST,)
HOME = ROOT / "personal"


def connect(name, channels):
    lib = Path(sys.prefix) / "lsl/unpacked/org.labstreaminglayer.liblsl.pkg/Payload/lsl.framework/lsl"
    if lib.exists():
        os.environ.setdefault("PYLSL_LIB", str(lib))
    import pylsl
    streams = [s for s in pylsl.resolve_streams(wait_time=2)
               if s.type().upper() == "EEG" and s.name() == name]
    if len(streams) != 1:
        raise ValueError(f"{name} adında tek bir EEG yayını gerekiyor. Bulunan: {len(streams)}")
    stream = streams[0]
    fs = int(stream.nominal_srate())
    if not 100 <= fs <= 2048 or fs != stream.nominal_srate():
        raise ValueError("100–2048 Hz arası tam sayı örnekleme hızı gerekiyor.")
    inlet = pylsl.StreamInlet(stream, max_buflen=6, recover=False,
                             processing_flags=pylsl.proc_clocksync)
    inlet.open_stream(timeout=5)
    info = inlet.info(timeout=5)
    ch = info.desc().child("channels").child("channel")
    available = []
    for _ in range(stream.channel_count()):
        available.append(ch.child_value("label"))
        ch = ch.next_sibling("channel")
    if (len(channels) < 2 or len(set(channels)) != len(channels)
            or any(not c or available.count(c) != 1 for c in channels)):
        raise ValueError(f"Kanal etiketleri eşleşmedi. Yayında {available} var.")
    inlet.time_correction(timeout=5)
    return inlet, fs, [available.index(c) for c in channels], pylsl.local_clock


def valid(x, stamps, fs, now):
    gaps = np.diff(stamps)
    return (len(stamps) == fs * SECONDS and x.shape[1] == len(stamps)
            and np.isfinite(x).all() and np.isfinite(stamps).all()
            and gaps.min() > 0 and gaps.max() <= 3 / fs
            and abs(stamps[-1] - stamps[0] - (SECONDS - 1/fs)) <= 0.05
            and -0.05 <= now - stamps[-1] <= 0.35
            and np.all(np.ptp(x, axis=1) > 0.5) and np.max(np.ptp(x, axis=1)) < 250)


def window(source):
    inlet, fs, indexes, clock = source
    start = clock()
    rows, stamps = [], []
    while len(rows) < fs * SECONDS:
        sample, stamp = inlet.pull_sample(timeout=0.5)
        if sample is None or clock() > start + SECONDS + 1:
            raise TimeoutError("EEG verisi zamanında gelmedi.")
        if stamp >= start:
            rows.append(sample)
            stamps.append(stamp)
    x = np.asarray(rows, dtype=float)[:, indexes].T
    if not valid(x, np.array(stamps), fs, clock()):
        raise ValueError("Zaman damgası, sinyal ölçeği veya elektrot teması uygunsuz.")
    return x


def record(args):
    HOME.mkdir(exist_ok=True, mode=0o700)
    path = HOME / (args.session + ".npz")
    if path.exists():
        raise ValueError(f"Kayıt zaten var. Yeni oturum ismi seç: {path}")
    source = connect(args.stream, args.channels)
    fs = source[1]
    xs, ys = [], []
    order = np.random.default_rng().permutation(np.repeat(np.arange(len(LABELS)), args.n))
    print("Hareket etmeden ekrandaki görevi hayal et. Dinlen yazınca imgelemeyi bırak.")
    print("Seçili kanallar mikrovolt olmalı.", args.channels, fs, "Hz")
    for i, label in enumerate(order, 1):
        if (i-1) % 20 == 0:
            input("Hazır olunca Enter'a bas. ")
        for attempt in range(3):
            print(f"{i}/{len(order)}   •   Ara", flush=True)
            time.sleep(2)
            print("   >>>", TASKS[label], flush=True)
            time.sleep(0.5)
            try:
                trial = window(source)
                break
            except (ValueError, TimeoutError) as exc:
                print(REST, exc)
                if attempt == 2:
                    raise
        xs.append(trial)
        ys.append(label)
        tmp = path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, x=xs, y=ys, fs=fs, channels=args.channels,
                            complete=i == len(order))
        tmp.replace(path)
    print("Kayıt tamamlandı.", path)


def load(name):
    with np.load(HOME / (name + ".npz"), allow_pickle=False) as data:
        if not data["complete"] or set(data["y"]) != set(range(len(LABELS))):
            raise ValueError("Eksik oturum")
        return data["x"], data["y"], int(data["fs"]), tuple(data["channels"])


def train(args):
    x, y, fs, channels = load(args.train)
    xt, yt, ft, ct = load(args.test)
    if args.train == args.test or np.array_equal(x, xt):
        raise ValueError("Bağımsız iki oturum gerekli.")
    if fs != ft or channels != ct:
        raise ValueError("Oturumların kanalları ve hızları aynı olmalı.")
    model = fit(x, y, fs, channels, LABELS)
    evaluate(model, xt, yt, HOME)


def live(args):
    decoder = None
    is_transfer = getattr(args, "transfer", False)
    repeats = getattr(args, "repeats", 1)
    calibration = getattr(args, "calibration", None)
    if not is_transfer and (calibration or repeats != 1):
        raise ValueError("Kalibrasyon ve tekrar seçenekleri için --transfer kullanın.")
    if is_transfer:
        from transfer import Online, load_model, calibrated
        from cohort import Recording
        from eeg import covariances
        from repeated import pool
        model = load_model()
        if calibration:
            x, y, hz, channels = load(calibration)
            if channels != tuple(model["channels"]) or hz not in (250,256):
                raise ValueError("Kalibrasyon kanalları veya hızı uyumsuz.")
            active = y < 4
            cov = covariances(x[active],hz)
            model = calibrated(model, Recording("local",cov,y[active],np.zeros(len(cov),bool)))
        decoder = Online(model)
        print("Çok merkezli model • Dinlenme sınıfı yok. Yalnızca ekranda yön tahmini.")
    elif args.group:
        from cohort import OUT, Decoder
        model = joblib.load(OUT / "model.joblib")
        decoder = Decoder(model)
        print("Grup modeli • Dinlenme sınıfı yok. Yalnızca ekranda yön tahmini.")
    else:
        model = joblib.load(HOME / "model.joblib")
    source = connect(args.stream, model["channels"])
    allowed = (250, 256) if is_transfer else (model["fs"],)
    if calibration and hz != source[1]:
        raise ValueError("Kalibrasyon ile canlı yayın aynı hızda olmalı.")
    if source[1] not in allowed or tuple(model["labels"]) != (DIRECTIONS if decoder else LABELS):
        raise ValueError("Model sınıfları veya örnekleme hızı uyuşmuyor.")
    print("Ekran testi başladı. Çıkmak için Ctrl+C.")
    while True:
        windows = []
        for index in range(repeats):
            if repeats > 1:
                print(REST, "• Ara", flush=True)
                time.sleep(2)
            print(REST, f"• Aynı görevi hayal et ({index+1}/{repeats})", flush=True)
            time.sleep(0.5)
            trial = window(source)
            if decoder is None:
                windows.append(predict(model, trial[None])[0])
            else:
                windows.append(decoder.predict(trial[None], source[1], model["channels"])[0])
        scores = windows[0] if repeats == 1 else pool(windows)
        direction = decide(scores, model["labels"])
        print(direction, describe(direction), "• en yüksek skor", f"{scores.max():.1%}", flush=True)
        time.sleep(0.5)


def session_name(value):
    if not value.replace("-", "").replace("_", "").isalnum():
        raise argparse.ArgumentTypeError("Oturum ismi olarak harf ve rakam kullan.")
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    p = commands.add_parser("kaydet")
    p.add_argument("session", type=session_name)
    p.add_argument("--stream", required=True)
    p.add_argument("--channels", nargs="+", required=True)
    p.add_argument("--n", type=int, default=30, choices=range(1, 101), metavar="1-100")
    p.set_defaults(func=record)
    p = commands.add_parser("egit")
    p.add_argument("train", type=session_name)
    p.add_argument("test", type=session_name)
    p.set_defaults(func=train)
    p = commands.add_parser("dene")
    p.add_argument("--stream", required=True)
    variant = p.add_mutually_exclusive_group()
    variant.add_argument("--transfer", action="store_true", help="Üç kaynaklı modeli ekranda dene")
    variant.add_argument("--group", action="store_true", help="22 kanal 250 Hz grup modelini ekranda dene")
    p.add_argument("--repeats", type=int, choices=range(1,6), default=1)
    p.add_argument("--calibration", type=session_name, help="İlk gün kaydının adı")
    p.set_defaults(func=live)
    args = parser.parse_args()
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("DUR • İptal edildi.")
    except Exception as exc:
        sys.exit(f"DUR • {exc}")
