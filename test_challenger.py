import unittest
from unittest.mock import patch
import json
import numpy as np
import challenger as c


def fixture(i):
    p = [0.4, 0.35, 0.25]
    return dict(
        kind="backtest",
        result=["0 × 1", "1 × 0", "1 × 1"][i % 3],
        models={k: p for k in c.BASE},
        trainedThrough="2024-01-01",
        date=f"2025-0{i//6 + 1}-01",
        id=str(i),
        league="A" if i % 2 else "B",
    )


class TestChallenger(unittest.TestCase):
    def test_weights(self):
        prob = np.full((10, 5, 3), 1 / 3)
        prob[:, 1, :] = [0.6, 0.2, 0.2]
        w = c._weights(prob, np.zeros(10, int))
        self.assertAlmostEqual(w.sum(), 1.0)
        self.assertAlmostEqual(w[1], 1.0, places=4)

    def test_exclusions(self):
        f = fixture(0)
        self.assertFalse(c.evaluate_challengers([f])["metrics"])
        with self.assertRaises(ValueError):
            c.evaluate_challengers([f, f])
        with self.assertRaises(ValueError):
            c.evaluate_challengers([dict(f, trainedThrough="2025-01-01")])
        with self.assertRaises(ValueError):
            c.evaluate_challengers(
                [dict(f, models={k: [0.7, 0.6, 0.5] for k in c.BASE})]
            )

    @patch("challenger.WARMUP", 6)
    def test_temporal(self):
        rows = [fixture(i) for i in range(18)]
        report = c.evaluate_challengers(rows)
        json.dumps(report, allow_nan=False)
        self.assertEqual(
            {m["n"] for m in report["metrics"] if m["league"] == "Todas"}, {12}
        )
        self.assertEqual(len(report["metrics"]), 9)
        self.assertFalse(any(m["eligible"] for m in report["metrics"]))
        rows[-1]["result"] = "5 × 0"
        later = c.evaluate_challengers(rows + [dict(rows[0], kind="live")])
        self.assertEqual(report["weights"], later["weights"])
