import json
from copy import deepcopy
from datetime import datetime, UTC, timedelta
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import signals as s


class ProspectiveTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.archive = Path(tmp.name) / "observations.jsonl"
        patcher = patch.object(s, "LOG", self.archive)
        patcher.start()
        self.addCleanup(patcher.stop)
        env = patch.dict(os.environ, {"SIGNALS_PUBLISH": "no"})
        env.start()
        self.addCleanup(env.stop)
        self.now = datetime(2026, 2, 1, 12, tzinfo=UTC)
        self.start = self.now + 2 * s.HOUR
        self.match = dict(
            id="a",
            kind="live",
            home="A",
            away="B",
            league="Liga",
            recorded=self.now.isoformat(),
            kickoff=self.start.isoformat(),
            models={"Poisson": [0.5, 0.2, 0.3]},
            version="1",
            stats=[dict(n=20, rest=4), dict(n=7, rest=10)],
        )
        self.data = {"matches": [self.match]}

    def rows(self):
        return [json.loads(line) for line in self.archive.read_text().splitlines()]

    def test_pre_match_capture_no_mutation_no_retroactive_or_late_use(self):
        self.match["weather"] = dict(
            temp=23,
            rain=14,
            wind=25,
            hour=self.match["kickoff"],
            collectedAt=self.now.isoformat(),
        )
        before = deepcopy(self.data)
        s.evaluate(self.data, self.now, False)
        self.assertFalse(self.archive.exists())
        r = s.evaluate(self.data, self.now, True)
        self.assertEqual(r["coverage"]["weather"], 1)
        self.assertEqual(self.data, before)
        s.evaluate(self.data, self.now + timedelta(minutes=30), True)
        s.evaluate(self.data, self.start - timedelta(seconds=1), True)
        s.evaluate(self.data, self.start, True)
        self.assertEqual([e["phase"] for e in self.rows()], ["1–24h", "<1h"])
        self.match.update(kind="backtest")
        self.assertEqual(s.evaluate(self.data, self.now, True)["eligible"], 0)
        self.match.update(kind="live", stale=True)
        self.assertEqual(s.evaluate(self.data, self.now, True)["eligible"], 0)

    def test_licensed_both_clubs_historical_and_complete_only(self):
        valid = dict(
            home="A",
            away="B",
            league="Liga",
            through=self.now.isoformat(),
            publishedAt=self.now.isoformat(),
            source="https://example.org",
            xg=[1.2, 0.9, 1.5, 0.8],
            sample=[10, 9],
            injuries=[0, 3],
            suspensions=[0, 1],
        )
        self.assertEqual(
            set(s.licensed(valid, self.match, self.now)),
            {"xg", "injuries", "suspensions"},
        )
        for bad in [
            dict(home="B"),
            dict(league="Outros"),
            dict(source="https://example.org?q=secret"),
            dict(through=self.start.isoformat()),
            dict(publishedAt=self.start.isoformat()),
        ]:
            self.assertFalse(s.licensed(valid | bad, self.match, self.now))
        for bad in [
            dict(xg=[1, 2, 3, float("nan")]),
            dict(sample=[1, 8]),
            dict(sample=[True, True]),
        ]:
            self.assertNotIn("xg", s.licensed(valid | bad, self.match, self.now))
        self.assertNotIn(
            "injuries", s.licensed(valid | dict(injuries=[0]), self.match, self.now)
        )

    def test_disputed_and_unconfirmed_notes_not_counts(self):
        note = dict(
            team="A",
            type="Desfalque",
            player="Pessoa",
            status="Confirmado",
            source="https://example.org",
            date=self.now.isoformat(),
            collectedAt=self.now.isoformat(),
        )
        self.data["details"] = {
            "a": {
                "A": [
                    note,
                    note,
                    dict(note, status="Rumor"),
                    dict(note, type="Suspensão", date=self.start.isoformat()),
                ]
            }
        }
        r = s.evaluate(self.data, self.now, True)
        self.assertEqual(r["coverage"]["injuries"], 0)
        self.assertEqual(len(self.rows()[0]["signals"]["context"]["events"]), 1)
        self.assertNotIn("Pessoa", self.archive.read_text())

    def test_market_is_matched_and_no_rescheduling_leak(self):
        self.match.update(
            book="house",
            odds=[2, 3, 4],
            quotedAt=self.now.isoformat(),
            oddsCollectedAt=self.now.isoformat(),
        )
        r = s.evaluate(self.data, self.now, True)
        self.assertEqual(r["coverage"]["market"], 1)
        self.assertAlmostEqual(sum(self.rows()[0]["forecast"]["market"]), 1)
        self.match["result"] = "1 × 2"
        s.evaluate(self.data, self.start + s.HOUR, True)
        self.assertEqual(len(self.rows()), 1)
        after = self.start + 3 * s.HOUR
        s.evaluate(self.data, after, True)
        next_round = after + s.HOUR
        r = s.evaluate(self.data, next_round, False)
        self.assertEqual(r["metrics"][0]["n"], 1)
        self.assertEqual(r["metrics"][0]["signal"], "market")
        self.match["result"] = "2 × 1"
        r = s.evaluate(self.data, next_round, False)
        self.assertEqual(r["conflicts"], 1)
        self.assertFalse(r["metrics"])
        self.match["kickoff"] = (self.start + s.HOUR).isoformat()
        self.assertFalse(s.evaluate(self.data, next_round, True)["metrics"])

    def test_opt_in_and_ambiguous_feed(self):
        with patch.object(s, "build_opener") as opener:
            self.assertEqual(s.optional_feed(True), ({}, "disabled"))
            opener.assert_not_called()
            os.environ.update(
                SIGNALS_URL="https://example.org/token", SIGNALS_PUBLISH="yes"
            )
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = json.dumps([self.match, self.match]).encode()
            rows, status = s.optional_feed(True)
            self.assertEqual(status, "ok")
            self.assertIsNone(rows["a", self.start])
            opener.return_value.open.side_effect = ValueError("secret")
            self.assertEqual(s.optional_feed(True), ({}, "failed"))

    def test_signal_warmup_and_independent_fit(self):
        p = self.match["models"]["Poisson"]
        train = [([i % 7], p, i % 3) for i in range(120)]
        self.assertIsNone(s.candidate(train[:50], [2], p))
        q = s.candidate(train, [2], p)
        self.assertAlmostEqual(sum(q), 1)
        self.assertTrue(all(0 < x < 1 for x in q))
        self.assertIsNone(s.candidate([([0], p, y) for _, _, y in train], [2], p))
