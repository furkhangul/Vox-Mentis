import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.io import loadmat
from scipy.special import softmax

import personal
from transfer import (OUT, Online, PEOPLE, PHYSIO, CHANNELS, sessions, train_hands, aggregate,
                      load_model, fit_fold, stats)
from extra_data import paths, verify, physio_run, zju_run


class TransferChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = load_model()
        cls.report = json.loads((OUT / "metrics.json").read_text())
        with np.load(OUT / "predictions.npz") as data:
            cls.scores = dict(data)

    def test_original_labels_and_samples(self):
        path = verify("zju", paths("Z01")[1][0])
        x, y = next(zju_run(path))
        raw = loadmat(path)
        np.testing.assert_array_equal(raw["EEG_data"][11,384:1152,0], x[0,0])
        mapping = {1:0,2:1,3:3,4:2}
        np.testing.assert_array_equal(y, [mapping[a] for a in raw["labels"].ravel()[:16]])
        for p, hz in (("P001",160), ("P088",128)):
            x, y, fs = physio_run(verify("physio",paths(p)[1][0]))
            self.assertEqual(fs, hz)
            self.assertEqual(x.shape, (len(y),22,3*hz))
            self.assertEqual(set(y), {0,1})

    def test_coverage_and_participant_split(self):
        self.assertEqual(set(self.model["people"]), set(PEOPLE))
        self.assertEqual(set(self.model["hand_people"]),set(PHYSIO))
        self.assertEqual(self.model["trials"],16696)
        self.assertEqual(self.model["hand_trials"],4917)
        self.assertEqual(len(self.report["sessions"]),48)
        for name, row in self.report["sessions"].items():
            self.assertEqual(set(row["people"]),set(PEOPLE)-{name[:3]})
            self.assertEqual("calibrated" in row, name.endswith("E"))
            self.assertEqual(row["group"]["trials"],288 if name[0]=="A" else 400)

    def test_no_lookahead(self):
        c = sessions("Z01")[0].c[:10]
        batch = Online(self.model).score(c)
        online = Online(self.model)
        one = np.concatenate([online.score(sample[None]) for sample in c])
        np.testing.assert_allclose(one,batch,atol=1e-9)
        with self.assertRaises(ValueError):
            online.predict(None, 250, CHANNELS[::-1])
        with self.assertRaises(ValueError):
            online.predict(None, 160, CHANNELS)

    def test_retrain_without_participant(self):
        # Bağımsız tekrar. A02'nin iki gününü en başta yükleme dışında tut.
        total, people = aggregate([s for s in PEOPLE if s != "A02"])
        m = fit_fold(total, train_hands(), people)
        yhat = softmax(Online(m).score(sessions("A02")[1].c), axis=1)
        np.testing.assert_allclose(yhat,self.scores["A02E_group"],atol=1e-8)

    def test_metrics(self):
        for group,names in (("paired",self.report["paired_sessions"]),
                            ("both",list(self.report["sessions"])),
                            ("day2",[s+"E" for s in PEOPLE])):
            truth = np.concatenate([self.scores[n+"_y"] for n in names])
            for key, row in self.report[group].items():
                p = np.concatenate([self.scores[n+"_"+key] for n in names])
                np.testing.assert_allclose(p.sum(1),1)
                self.assertEqual(row,stats(truth,p))

    def test_pooled_predictions(self):
        from repeated import pool, simulate
        y = np.array([0,1,2,3,3,2,0,1,0])
        p = np.eye(4)[y]
        labels, scores = simulate(y,p,2)
        np.testing.assert_array_equal(labels,np.arange(4))
        np.testing.assert_array_equal(labels,scores.argmax(1))
        np.testing.assert_allclose(scores.sum(axis=1),1)
        with self.assertRaises(ValueError):
            pool(np.array([[0,np.nan,1,0]]))

    def test_calibrated_repeats(self):
        x,y = next(zju_run(verify("zju", paths("Z01")[1][0])))
        x = np.concatenate((x, x[:1]))
        y = np.append(y,4)
        self.assertEqual(len(set(y)), 5)
        with patch.object(personal,"connect",return_value=(None,256)), \
                patch.object(personal,"load",return_value=(x,y,256,tuple(CHANNELS))), \
                patch.object(personal,"window", side_effect=[x[0],x[1],TimeoutError]), \
                patch("time.sleep"), patch("builtins.print") as output:
            with self.assertRaises(TimeoutError):
                personal.live(SimpleNamespace(transfer=True,stream="fixture",repeats=2,calibration="test"))
            self.assertEqual(str(output.call_args_list).count("en yüksek skor"),1)

    def test_lsl_preview(self):
        x,_ = next(zju_run(verify("zju", paths("Z01")[1][0])))
        with patch.object(personal,"connect",return_value=(None,256)), \
                patch.object(personal,"window", side_effect=[x[0],TimeoutError]), \
                patch("time.sleep"), patch("builtins.print") as output:
            with self.assertRaises(TimeoutError):
                personal.live(SimpleNamespace(transfer=True,stream="fixture"))
            self.assertIn("en yüksek skor",str(output.call_args_list))


if __name__ == "__main__":
    unittest.main()
