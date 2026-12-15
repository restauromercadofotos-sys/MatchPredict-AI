import json
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import journal
import multiple_checks as checks
from test_journal import NOW, AFTER, games
from multiples import analyze


def card(day, code, hit):
    key = (("a", 0), ("b", int(code == "E")))
    return dict(date=day, strategy=code, key=key, size=2, p=.3, hit=hit,
                models={"Poisson": .3, "Logística": .2, "Frequência": .1})


class TestMultipleChecks(unittest.TestCase):
    def test_bootstrap_with_shared_dates_and_sparse_groups(self):
        days = [(2., 4), (-1., 3)] * 20
        v = checks._estimate(days)
        self.assertEqual(v, checks._estimate(list(days)))
        self.assertAlmostEqual(v["mean"], 1/7)
        self.assertEqual(v["days"], 40)
        self.assertLess(v["lo"], v["mean"])
        self.assertGreater(v["hi"], v["mean"])
        self.assertIsNone(checks._estimate(days[:5])["lo"])
        rows = [card(str(i), "A", False) for i in range(60)]
        self.assertIsNone(checks._calibration(rows)["lo"])

    def test_dedup_calibration_and_disagreement(self):
        rows = [card("2026-04-01", "A", True), card("2026-04-01", "D", True),
                card("2026-04-01", "E", False)]
        r = checks._report(rows, True)[0]
        self.assertEqual(r["n"], 2)
        self.assertEqual(r["observed"], .5)
        self.assertAlmostEqual(r["ece"], .2)
        self.assertAlmostEqual(r["spread"], .1)
        self.assertEqual(r["adaptive"]["duplicate"], 1)

    def test_per_size_lag_and_no_future_hits(self):
        days = {}
        for i in range(83):
            day = (date(2026,1,1)+timedelta(days=i)).isoformat()
            days[day] = {k: card(day,k,k=="E") for k in ("A","E")}
        self.assertEqual(checks._walk(days)["changed"], 1)
        self.assertEqual(checks._walk(days)["delta"]["n"], 1)
        days[day]["E"]["hit"] = False
        self.assertEqual(checks._walk(days)["changed"], 1)
        self.assertEqual(checks._walk(days)["delta"]["mean"], 0)

    def test_residual_pairs_exclude_shared_teams_and_future(self):
        matches = [dict(x, kind="backtest", trainedThrough="2026-06-01",
                        result="1 × 0") for x in games(4)]
        matches[1]["result"] = "1 × 1"
        matches[2].update(league="Other", home=matches[0]["home"])
        matches[3]["trainedThrough"] = matches[3]["date"]
        r = checks._dependence(matches)
        self.assertEqual(r["same"]["n"], 1)
        self.assertEqual(r["different"]["n"], 1)
        self.assertAlmostEqual(r["same"]["mean"], -.24)

    def test_read_only_and_sample_separation(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            items = games()
            journal.process(items, [analyze(items, simulate=False)], NOW, True, path)
            for m in items:
                m["result"] = "2 × 0"
            journal.process(items, [], AFTER, True, path)
            before = [f.read_bytes() for f in path.iterdir()]
            report = checks.evaluate(dict(matches=items), path)
            self.assertEqual(before,[f.read_bytes() for f in path.iterdir()])
            self.assertEqual(report["backtest"], [])
            self.assertTrue(report["live"][0]["n"])
            json.dumps(report, allow_nan=False)
