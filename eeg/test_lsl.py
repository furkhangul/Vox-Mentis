"""İsteğe bağlı donanım gerektirmeyen LSL kanal sırası ve zamanlama testi."""
import os
import sys
import threading
import time
from pathlib import Path
from uuid import uuid4

import numpy as np
from personal import connect, window


def check():
    lib = Path(sys.prefix) / "lsl/unpacked/org.labstreaminglayer.liblsl.pkg/Payload/lsl.framework/lsl"
    if lib.exists():
        os.environ.setdefault("PYLSL_LIB", str(lib))
    import pylsl
    name = "HandPilot-test-" + uuid4().hex
    fs = 100
    info = pylsl.StreamInfo(name, "EEG", 3, fs, "float32", name)
    node = info.desc().append_child("channels")
    for lab in ("C3", "Cz", "C4"):
        node.append_child("channel").append_child_value("label", lab)
    outlet = pylsl.StreamOutlet(info)
    stop = threading.Event()

    def generate():
        start = pylsl.local_clock()
        i = 0
        while not stop.is_set():
            stamp = start + i/fs
            time.sleep(max(0, stamp - pylsl.local_clock()))
            a = 5*np.sin(2*np.pi*i/10)
            outlet.push_sample([a, 2*a, 3*a], timestamp=stamp)
            i += 1
    thread = threading.Thread(target=generate, daemon=True)
    thread.start()
    try:
        source = connect(name, ["C4", "C3"])
        data = window(source)
        assert data.shape == (2, 300)
        np.testing.assert_allclose(data[0], 3*data[1], atol=1e-5)
        print("LSL sentetik yayın testi geçti. Kanal sırası ve 300 örnek doğrulandı.")
    finally:
        stop.set()
        thread.join()


if __name__ == "__main__":
    check()
