"""Check information boundaries, numerical invariants, and the public arithmetic."""
import csv
from dataclasses import replace
from pathlib import Path
import unittest

import numpy as np
import information_test as demo


def report(name):
    with (Path(__file__).parent / "reports" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


class InformationTests(unittest.TestCase):
    def setUp(self):
        self.before, self.after, _ = demo.simulate(rows=30)

    def test_no_future_dependency(self):
        first = demo.forecast(self.before)
        flipped = replace(self.after, realized_move=-self.after.realized_move)
        # A move reversal cannot change the fitted weights or the past.
        w = demo.infer_weights(self.before, self.after)
        np.testing.assert_array_equal(w, demo.infer_weights(self.before, flipped))
        np.testing.assert_allclose(w.sum(axis=1), 0, atol=1e-12)
        value = demo.reconstruct(self.before, self.after, repeat=False)
        np.testing.assert_allclose(-value, demo.reconstruct(self.before, flipped, repeat=False))
        np.testing.assert_array_equal(first, demo.forecast(self.before))

    def test_missing_second_report(self):
        x = replace(self.after, later_reading=np.full(30, np.nan))
        np.testing.assert_array_equal(demo.reconstruct(self.before, x),
                                      demo.reconstruct(self.before, x, repeat=False))

    def test_relabel_stocks(self):
        a = self.after
        swapped = replace(a, asset_history=a.asset_history[..., ::-1],
                          asset_flow=a.asset_flow[..., ::-1], realized_move=a.realized_move[:, ::-1])
        np.testing.assert_allclose(demo.reconstruct(self.before, swapped),
                                   demo.reconstruct(self.before, a), atol=1e-10)

    def test_placebo_and_signal(self):
        # Loose bounds. This checks the simulation, not the real challenge.
        hits = list(demo.experiment(123, 1000).values())
        self.assertTrue(390 < hits[0] < 610 and 390 < hits[-1] < 610)
        self.assertGreater(hits[2], hits[1])
        self.assertGreater(hits[2], hits[-1] + 150)

    def test_public_history(self):
        a = {r["model"]: float(r["reported_accuracy"]) for r in report("after_cygnus.csv")}
        self.assertEqual(a["Lepus"], 0.9197)
        self.assertLess(a["Hydrus"], a["Antlia"])
        self.assertAlmostEqual(a["Lepus"] - a["Rigel"], 0.0002)

    def test_changes(self):
        for r in report("rigel_to_lepus.csv"):
            delta = int(r["hits"]) - int(r["old_hits"])
            self.assertEqual(delta, int(r["net"]))
            fixed, lost = demo.audit_switches(int(r["changes"]), delta)
            self.assertEqual(fixed - lost, delta)
            self.assertEqual(fixed + lost, int(r["changes"]))
        with self.assertRaises(ValueError):
            demo.audit_switches(7, 4)
        with self.assertRaises(ValueError):
            demo.audit_switches(5, 7)


if __name__ == "__main__":
    unittest.main()
