from datetime import datetime, UTC
import json
import unittest
from unittest.mock import patch

import numpy as np
from models import _score_probs
import shadow

NOW = datetime(2026, 3, 15, 12, tzinfo=UTC)


def fixture(i):
    month = 1 + i // 9
    p = _score_probs(1.1 + 0.05 * i, 1.3, 0.0)
    models = {name: p for name in shadow.BASE}
    models["Logística"] = [0.65, 0.2, 0.15]
    return dict(
        kind="backtest",
        date=f"2026-{month:02}-01",
        id=str(i),
        league="Liga",
        trainedThrough="2025-12-30",
        result=["2 × 0", "0 × 0", "0 × 1"][i % 3],
        home="A",
        away="B",
        stats=[{"n": i % 12}, {"n": 25}],
        models=models,
    )


class ShadowTests(unittest.TestCase):
    def test_means(self):
        pairs = np.array(
            [(i, j) for i in [0.1, 0.6, 1, 3, 5] for j in [0.1, 0.6, 1, 3, 5]]
        )
        np.testing.assert_allclose(
            shadow.rates([_score_probs(a, b, 0.0) for a, b in pairs]), pairs, atol=1e-6
        )
        with self.assertRaises(ValueError):
            shadow.rates([[0.2, 0.2, 0.2]])

    def test_cutoffs(self):
        with self.assertRaises(ValueError):
            shadow.evaluate([fixture(0), fixture(0)], NOW)
        with self.assertRaises(ValueError):
            shadow.evaluate([dict(fixture(2), trainedThrough="2026-01-01")], NOW)
        self.assertFalse(shadow.evaluate([fixture(0)], NOW)["forecasts"])

    @patch.object(shadow, "WARMUP", 9)
    def test_time_and_reference(self):
        past = [fixture(i) for i in range(27)]
        match = dict(
            fixture(28),
            kind="live",
            date="2026-03-18",
            result=None,
            kickoff="2026-03-18T20:00:00Z",
            recorded="2026-03-13T10:00:00Z",
        )
        rows = past + [
            match,
            dict(match, id="expired", kickoff="2026-03-15T12:00:00Z"),
            dict(match, id="stale", stale=True),
            dict(match, id="future", recorded="2026-03-16T00:00:00Z"),
        ]
        hist = [dict(home="A", away="B", league="Liga", h=1, a=0, date="2025-12-29")]
        prior = json.dumps(rows)
        r = shadow.evaluate(rows, NOW, hist)
        self.assertEqual(json.dumps(rows), prior)
        self.assertEqual(list(r["forecasts"]), ["28"])
        self.assertEqual(r["forecasts"]["28"]["Poisson"], match["models"]["Poisson"])
        self.assertEqual([b["train"] for b in r["folds"]], [9, 18])
        self.assertEqual(r["goals"][0]["n"], 18)
        self.assertAlmostEqual(sum(r["goals"][0]["p"]), 1)
        for block in r["reliability"]:
            for points in block["classes"]:
                self.assertEqual(sum(b["n"] for b in points), 18)
        for m in r["metrics"]:
            self.assertEqual(m["n"], 18)
            self.assertAlmostEqual(sum(m["bias"]), 0)
            self.assertLessEqual(m["lo"], m["hi"])
            if m["model"] == "Poisson":
                self.assertEqual(m["delta"], 0)
        json.dumps(r, allow_nan=False)
        # No labels from the current month, nor games after the declared cutoff for Elo.
        rows[19]["result"] = "9 × 0"
        hist.append(dict(hist[0], date="2026-01-01", h=0, a=9))
        result = shadow.evaluate(rows, NOW, hist)
        self.assertEqual(result["forecasts"], r["forecasts"])
        self.assertEqual(result["folds"], r["folds"])
        self.assertNotEqual(result["metrics"], r["metrics"])

    def test_paired_scores(self):
        data = {"Poisson": np.array([[0.5, 0.3, 0.2]])}
        r = next(shadow.paired_metrics("L", np.array(["2026-02"]), data, np.array([0])))
        self.assertAlmostEqual(r["rps"], (0.25 + 0.04) / 2)
        self.assertAlmostEqual(r["brier"], 0.38)
        self.assertIsNone(r["lo"])
        self.assertIsNone(r["hi"])

    def test_entry_needs_complete_previous_edition(self):
        clubs = list(map(str, range(18)))
        history = [
            dict(league="Liga", home=a, away=b, date="2025-03-01")
            for a in clubs
            for b in clubs
            if a != b
        ]
        r = dict(fixture(0), home="novo", away="1")
        self.assertTrue(shadow.entrants([r], history).any())
        self.assertFalse(shadow.entrants([r], history[:-1]).any())
        self.assertFalse(shadow.entrants([dict(r, home="0")], history).any())

    @patch.object(shadow, "WARMUP", 9)
    def test_entrant_calibration_matches_filtered_games(self):
        clubs = list(map(str, range(18)))
        hist = [
            dict(league="Liga", home=a, away=b, date="2025-03-01", h=0, a=0)
            for a in clubs
            for b in clubs
            if a != b
        ]
        rows = [
            dict(fixture(i), home="1" if i % 2 else "novo", away="2") for i in range(27)
        ]
        r = shadow.evaluate(rows, NOW, hist)
        detail = r["entrantDetail"]
        self.assertEqual(detail["goals"][0]["n"], 9)
        self.assertEqual(detail["seasonMetrics"][0]["n"], 9)
        for model in detail["reliability"]:
            for bins in model["classes"]:
                self.assertEqual(sum(row["n"] for row in bins), 9)
