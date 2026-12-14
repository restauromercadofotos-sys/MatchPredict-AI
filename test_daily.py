from datetime import UTC, datetime, timedelta
from unittest import TestCase
from daily import assess, confirmed, upcoming, form, standings


class TestDaily(TestCase):
    now = datetime(2026, 12, 14, 12, tzinfo=UTC)

    def test_cutoff(self):
        row = dict(h=0, a=1, kickoff=self.now.isoformat())
        self.assertFalse(confirmed(row, self.now))
        self.assertTrue(confirmed(row, self.now + timedelta(minutes=130)))
        self.assertFalse(confirmed(dict(row, a=None), self.now + timedelta(days=1)))

    def test_market(self):
        m = dict(
            odds=[2, 4, 3],
            book="x",
            quotedAt=self.now.isoformat(),
            kickoff=(self.now + timedelta(hours=2)).isoformat(),
            p=[0.6, 0.25, 0.15],
        )
        assess(m, self.now)
        self.assertAlmostEqual(m["ev"][0], 0.2)
        self.assertAlmostEqual(m["fair"][0], 1 / 0.6)
        assess(m, self.now + timedelta(hours=1))
        self.assertIsNone(m["ev"])
        self.assertIsNone(m["odds"])

    def test_separate_dates_and_no_started_games(self):
        g = dict(
            kind="live",
            recorded=self.now.isoformat(),
            kickoff=(self.now + timedelta(hours=2)).isoformat(),
            p=[0.55, 0.2, 0.25],
            date="2026-12-14",
        )
        records = [
            dict(g, id="a"),
            dict(g, id="b"),
            dict(g, id="c", kickoff=self.now.isoformat()),
            dict(g, id="d", stale=True),
            dict(g, id="e", date="2026-12-15"),
        ]
        (batch,) = upcoming(records, self.now, None)
        self.assertEqual(batch["ids"], ["a", "b"])
        self.assertEqual(batch["evaluated"], 9)
        self.assertGreaterEqual(batch["simulations"], 100000)
        self.assertTrue(all(x["ev"] is None for x in batch["ranking"]))

    def test_form(self):
        rows = [dict(home="a", away="b", h=1, a=0, date="2026-12-12")] * 12
        self.assertEqual([s["points"] for s in form("a", rows)], [15, 30, 36])
        self.assertEqual(standings(rows, "2026-08-01")["b"]["rank"], 2)
