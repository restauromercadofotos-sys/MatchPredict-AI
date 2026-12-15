import json
import unittest
from pathlib import Path

import pipeline
import repairs


class HistoricReviews(unittest.TestCase):
    def setUp(self):
        raw = json.loads(Path("data/it.1-2024-25.json").read_text())
        italy = pipeline.parse(raw, "it.1", "2024-25")
        brazil = json.loads(Path("data/br/B2025.json").read_text())
        self.data = {"it.1": italy, repairs.BRAZIL: brazil}
        self.como = next(r for r in italy if r["home"] == "Como 1907" and r["date"] == "2025-05-23")
        self.chape = next(r for r in brazil if r["id"] == "a35d27bb5d2c113a5684")
        self.cuiaba = next(r for r in brazil if r["id"] == "7b667b02dc840bdfe162")

    def test_real_cache_and_utc(self):
        info = repairs.apply(self.data)
        self.assertEqual(info["applied"] + info["verified"], 12)
        self.assertEqual(info["conflicts"] + info["missing"], [])
        json.dumps(info, allow_nan=False)
        self.assertEqual((self.como["h"], self.como["a"]), (0, 2))
        self.assertEqual(self.chape["kickoff"], "2025-09-17T00:35:00+00:00")
        self.assertEqual(self.chape["date"], "2025-09-16")
        self.assertEqual(self.cuiaba["kickoff"], "2025-09-21T23:30:00+00:00")
        for rows in self.data.values():
            self.assertEqual(len(rows), 380)
            self.assertTrue(all(r["kickoff"] and None not in (r["h"], r["a"]) for r in rows))
        second = repairs.apply(self.data)
        self.assertEqual(second["verified"], 12)
        self.assertEqual(second["applied"], 0)

    def test_avoid_overwriting_conflicts_or_ambiguous_rows(self):
        self.como.update(h=1, a=None)
        self.chape.update(h=4, kickoff=None)
        self.cuiaba.update(time=None)
        self.data[repairs.BRAZIL].append(self.cuiaba.copy())
        info = repairs.apply(self.data)
        self.assertEqual(len(info["conflicts"]), 3)
        self.assertIsNone(self.como["a"])
        self.assertIsNone(self.chape["kickoff"])
        self.assertIsNone(self.cuiaba["time"])

    def test_never_infer_schedule_or_insert_fixture(self):
        self.como.update(date="2025-05-22", h=None, a=None)
        info = repairs.apply({"it.1": [self.como]})
        self.assertEqual(len(info["missing"]), 12)
        self.assertEqual(info["applied"], 0)
        self.assertIsNone(self.como["h"])
