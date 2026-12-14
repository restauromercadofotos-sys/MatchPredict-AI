import unittest
import json
import math
from pipeline import parse, record, evaluate, PUBLIC, LEDGER


class PipelineTest(unittest.TestCase):
    def test_dst_and_identity(self):
        row = dict(
            team1=" A ", team2="B", date="2026-07-01", time="16:00", score=[0, 0]
        )

        def convert(*rows):
            return parse(dict(matches=rows), "en.1", "2025-26")

        (x,) = convert(row, row)
        self.assertEqual((x["time"], x["h"]), ("12:00", 0))
        (y,) = convert(dict(row, date="2026-01-01"))
        self.assertEqual(y["time"], "13:00")
        self.assertEqual(x["id"], y["id"])
        with self.assertRaises(ValueError):
            convert(row, dict(row, score=[1, 1]))
        (z,) = convert(dict(row, time=None))
        self.assertIsNone(z["kickoff"])

    def test_immutable(self):
        ledger = {}
        x = dict(
            id="a",
            recorded="10",
            kickoff="13",
            models={},
            trainedThrough="09",
            stale=False,
            version="1",
        )
        record(ledger, x)
        record(ledger, x)
        record(ledger, dict(x, recorded="11", models={"p": 1}))
        self.assertEqual(len(ledger["a"]), 2)
        self.assertEqual(ledger["a"][0], x)
        with self.assertRaises(ValueError):
            record(ledger, dict(x, recorded="13"))
        record(ledger, dict(x, recorded="14", kickoff="17"))
        self.assertEqual(len(ledger["a"]), 2)

    def test_scores(self):
        r = evaluate([([0.6, 0.1, 0.3], 0)])
        self.assertAlmostEqual(r["brier"], 0.26)
        self.assertAlmostEqual(r["loss"], -math.log(0.6))
        self.assertEqual(r["accuracy"], 1)
        self.assertEqual(sum(x["n"] for x in r["bins"]), 3)

    def test_artifacts(self):
        data = json.loads(PUBLIC.read_text())
        ledger = json.loads(LEDGER.read_text())
        self.assertTrue(data["metrics"])
        self.assertEqual(len({m["id"] for m in data["matches"]}), len(data["matches"]))
        for m in data["matches"]:
            if m["kind"] == "backtest":
                self.assertLess(m["trainedThrough"][:7], m["date"][:7])
                self.assertIsNone(m["recorded"])
            else:
                self.assertLess(m["recorded"], m["kickoff"])
                self.assertTrue(
                    any(s["models"] == m["models"] for s in ledger[m["id"]])
                )
            for p in m["models"].values():
                self.assertAlmostEqual(sum(p), 1)
                self.assertTrue(all(0 < x < 1 for x in p))
