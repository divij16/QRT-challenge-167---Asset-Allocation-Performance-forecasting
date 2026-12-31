"""Run from the repository root with python -m unittest -v."""
import csv
from pathlib import Path
import unittest
import numpy as np

import cygnus_demo as demo


def read(name):
    with (Path(__file__).parent / "reports" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


class DemoTests(unittest.TestCase):
    def test_identification(self):
        out = demo.portfolio_example()
        np.testing.assert_allclose(out["previous_bp"], [100, 100])
        np.testing.assert_allclose(out["signed_value"], [-90, -130])
        np.testing.assert_allclose(out["inferred"], [0.5, -0.3, -0.2])
        np.testing.assert_allclose(out["realized_bp"], [10, -30])
        self.assertAlmostEqual(out["estimate_bp"], 10)

    def test_second_reading(self):
        self.assertEqual(demo.paired_update(10, 26, 6, 65, 100), -3)
        self.assertEqual(demo.paired_update(10, 26, None, 65, 100), 10)
        self.assertEqual(demo.paired_update(10, 26, 26, 65, 100), 10)
        with self.assertRaises(ValueError):
            demo.paired_update(10, 26, 6, 65, 0)

    def test_factor_residuals(self):
        rng = np.random.default_rng(2)
        matrix = rng.normal(size=(80, 12))
        residual, factors = demo.daily_residuals(matrix)
        np.testing.assert_allclose(factors.T @ residual, 0, atol=1e-9)
        self.assertLess(np.linalg.norm(residual), np.linalg.norm(matrix))

    def test_final_change(self):
        args = (-0.04, 0.02, 0.04, 0.08, 0.01)
        self.assertAlmostEqual(demo.cygnus_margin(*args), 0.01304)
        self.assertAlmostEqual(demo.cygnus_margin(*args, weekly=False), -0.0338)
        self.assertEqual(demo.cygnus_margin(1, 0, 0, 0, 0), 1)

    def test_sign_and_audit_accounting(self):
        r = demo.comparison(np.array([0, 1, -1]), np.array([1, 1, 1]), np.array([0, 0, 0]))
        self.assertEqual((r["fixed"], r["broken"]), (2, 1))
        s = demo.search_demo()
        self.assertEqual(s["rows"], 1800)
        self.assertEqual(s["fixed"] - s["broken"], s["after"] - s["before"])
        self.assertLess(s["weights"][2], 0)

    def test_recorded_scores(self):
        scores = {r["model"]: r["reported_accuracy"] for r in read("scores.csv")}
        self.assertEqual(scores["ForecastTransitions"], "0.5131471603388766")
        self.assertAlmostEqual(float(scores["Cygnus"]) - float(scores["Sirius"]), 0.00813)
        self.assertEqual({k for k, v in scores.items() if not v}, {"Beacon", "Deneb", "Orion", "Lyra"})

    def test_validation_arithmetic(self):
        for cohort, gain, lost in (("recent", 207, 63), ("archive", 92, 23)):
            rows = [r for r in read("validation.csv") if r["cohort"] == cohort]
            hits = {r["model"]: int(r["hits"]) for r in rows}
            self.assertEqual(len({r["rows"] for r in rows}), 1)
            for row in rows:
                self.assertEqual(int(row["net_vs_sirius"]), int(row["hits"]) - hits["Sirius"])
            self.assertEqual(hits["Cygnus"] - hits["Sirius"], gain)
            self.assertEqual(hits["Cygnus"] - hits["Without Orion"], lost)

    def test_historical_evidence(self):
        forecast = {r["model"]: int(r["hits"]) for r in read("forecast_2015.csv")}
        self.assertEqual(forecast["ForecastTransitions"] - forecast["Previous sign"], 642)
        overlap = {int(r["lag"]): int(r["sign_matches"]) / int(r["comparisons"])
                   for r in read("overlap.csv")}
        self.assertGreater(overlap[2], overlap[1])
        self.assertAlmostEqual(overlap[20], 0.83974, places=5)


if __name__ == "__main__":
    unittest.main()
