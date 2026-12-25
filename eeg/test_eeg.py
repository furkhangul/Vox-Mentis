import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import joblib
import numpy as np

from bridge import STOP, preview
from eeg import DIRECTIONS, ROOT, REST, decide, predict
import personal
from train import load_session


class PilotTest(unittest.TestCase):
    def test_direction(self):
        for label, direction, turn in zip(DIRECTIONS, (1, 1, 1, -1), ("L", "R", "N", "N")):
            cmd = preview(label)
            self.assertEqual((cmd.d, cmd.turn), (direction, turn))
            self.assertTrue(cmd.drive)
        for label in (REST, None, "bilinmiyor"):
            self.assertEqual(preview(label), STOP)

    def test_decision(self):
        for probs in ([.55, .15, .1, .2], [1, 2], [np.nan, 1, 0, 0], [-1, 2, 0, 0]):
            self.assertEqual(decide(probs, DIRECTIONS), REST)
        self.assertEqual(decide([0, 0, 0, 0, 1], personal.LABELS), REST)
        self.assertEqual(decide([0, 1, 0, 0], DIRECTIONS), "SAĞ")

    def test_window(self):
        fs = 100
        times = np.arange(300)/fs
        x = np.random.default_rng(3).normal(size=(3, 300))
        self.assertTrue(personal.valid(x, times, fs, 3))
        self.assertFalse(personal.valid(x, times, fs, 4))
        self.assertFalse(personal.valid(x, times[::-1], fs, 3))
        self.assertFalse(personal.valid(x, times[:-1], fs, 3))
        self.assertFalse(personal.valid(x * 0, times, fs, 3))
        self.assertFalse(personal.valid(x * 100, times, fs, 3))
        with self.assertRaises(TimeoutError):
            personal.window((SimpleNamespace(pull_sample=lambda timeout: (None, None)), fs, [0, 1], lambda: 0))

    def test_public_predictions(self):
        model = joblib.load(ROOT / "demo/model.joblib")
        for name, prefix in (("A01E", ""), ("A02E", "transfer_")):
            x, y, _ = load_session(name)
            with np.load(ROOT / "demo" / (prefix + "predictions.npz")) as d:
                self.assertEqual(len(y), 288)
                np.testing.assert_array_equal(y, d["truth"])
                np.testing.assert_allclose(predict(model, x[:5]), d["scores"][:5], atol=1e-7)
                scores = d["scores"]
            result = json.loads((ROOT / "demo" / (prefix + "metrics.json")).read_text())
            self.assertAlmostEqual(result["accuracy"], (scores.argmax(1) == y).mean())
            self.assertEqual(result["accepted"], sum(decide(p, DIRECTIONS) != REST for p in scores))

    def test_personal_training(self):
        rng = np.random.default_rng(42)
        with tempfile.TemporaryDirectory() as tmp, patch.object(personal, "HOME", Path(tmp)):
            for name in ("first", "second"):
                np.savez(Path(tmp)/(name+".npz"), x=rng.normal(size=(20, 3, 300)),
                         y=np.tile(np.arange(5), 4), fs=100, channels=["C3", "Cz", "C4"], complete=True)
            with self.assertRaises(ValueError):
                personal.train(SimpleNamespace(train="first", test="first"))
            with patch("builtins.print"):
                personal.train(SimpleNamespace(train="first", test="second"))
            report = json.loads((Path(tmp)/"metrics.json").read_text())
            self.assertEqual(report["idle_trials"], 4)
            self.assertIn("false_moves", report)
            self.assertEqual(joblib.load(Path(tmp)/"model.joblib")["labels"], personal.LABELS)


if __name__ == "__main__":
    unittest.main()
