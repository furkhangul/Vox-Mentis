"""Kontrol için önce python cohort.py çalıştırın."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import personal
import json

import joblib
import numpy as np

from cohort import (OUT, SUBJECTS, Decoder, MIRROR, recording, mirror_features,
                    whiten, fit_group, prepare, stats)
from eeg import ROOT, features


class TransferTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = joblib.load(OUT / "model.joblib")
        cls.report = json.loads((OUT / "metrics.json").read_text())
        with np.load(OUT / "predictions.npz") as data:
            cls.data = dict(data)

    def test_participants_do_not_overlap(self):
        expected = {s+d for s in SUBJECTS for d in "TE"}
        self.assertEqual(set(self.model["sessions"]), expected)
        self.assertEqual(set(self.report["sessions"]), expected)
        self.assertEqual(set(self.data["sessions"]), expected)
        for name, row in self.report["sessions"].items():
            self.assertEqual(set(row["sessions"]), {n for n in expected if n[:3] != name[:3]})
        self.assertEqual(self.report["paired_sessions"], [s+"E" for s in SUBJECTS[1:]])

    def test_no_future_information(self):
        c = recording("A02E").c[:16]
        full = Decoder(self.model).from_cov(c)
        decoder = Decoder(self.model)
        parts = np.concatenate([decoder.from_cov(c[i:i+1]) for i in range(len(c))])
        np.testing.assert_allclose(parts, full, atol=1e-10)
        with self.assertRaises(ValueError):
            decoder.predict(None, 250, self.model["channels"][::-1])
        with self.assertRaises(ValueError):
            decoder.predict(None, 128, self.model["channels"])

    def test_group_preview(self):
        from train import load_session
        x, _, _ = load_session("A01E")
        with patch.object(personal, "connect", return_value=(None, 250)) as connect, \
                patch.object(personal, "window", side_effect=[x[0], TimeoutError]), \
                patch("time.sleep"), patch("builtins.print") as output:
            with self.assertRaises(TimeoutError):
                personal.live(SimpleNamespace(group=True, stream="fixture"))
            connect.assert_called_once_with("fixture", self.model["channels"])
            self.assertIn("en yüksek skor", str(output.call_args_list))

    def test_symmetry(self):
        c = recording("A01T").c[:6]
        x = features(c, whiten(c.mean(axis=0)))
        flipped = c[:, :, MIRROR][:, :, :, MIRROR]
        np.testing.assert_allclose(x[:, mirror_features()],
                                   features(flipped, whiten(flipped.mean(axis=0))), atol=1e-9)

    def test_paired_measurements(self):
        idx = [list(self.data["sessions"]).index(n) for n in self.report["paired_sessions"]]
        y = self.data["truth"][idx].ravel()
        self.assertEqual(len(y), 2304)
        for method, result in self.report["paired"].items():
            scores = self.data[method][idx].reshape(-1, 4)
            self.assertEqual(stats(y, scores), result)
        i = list(self.data["sessions"]).index("A02E")
        with np.load(ROOT / "demo/transfer_predictions.npz") as old:
            np.testing.assert_allclose(old["scores"], self.data["old"][i], atol=1e-6)
        self.assertEqual(self.report["loso"], stats(self.data["truth"].ravel(),
                                                   self.data["group"].reshape(-1, 4)))

    def test_repeat_held_out_fold(self):
        names = self.report["sessions"]["A02E"]["sessions"]
        model = fit_group([prepare(recording(n)) for n in names])
        self.assertFalse(any(n.startswith("A02") for n in model["sessions"]))
        p = Decoder(model).from_cov(recording("A02E").c)
        idx = list(self.data["sessions"]).index("A02E")
        np.testing.assert_allclose(p, self.data["group"][idx], atol=1e-7)


if __name__ == "__main__":
    unittest.main()
