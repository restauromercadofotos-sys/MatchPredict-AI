from datetime import datetime, UTC, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import integrity, prospective, journal
from pipeline import record, evaluate

START = datetime(2026, 12, 11, 2, 0, tzinfo=UTC)
P = [0.5, 0.25, 0.25]


class Validation(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "log.jsonl"

    def observe(self, minutes, stamp=None, **extra):
        now = START + timedelta(minutes=minutes)
        c = (
            START + timedelta(minutes=stamp if stamp is not None else minutes)
        ).isoformat()
        meta = {k: dict(collected=c) for k in integrity.source_keys("en.1", 2026)}
        r = dict(
            id="t",
            date="2026-12-10",
            league="Premier League",
            kickoff=START.isoformat(),
            h=1,
            a=0,
        )
        r.update(extra)
        report = integrity.monitor({"en.1": [r]}, meta, now, True, self.path)
        return r, report

    def test_midnight_in_progress_and_cached_partial(self):
        self.assertIsNone(self.observe(95)[0]["h"])
        self.assertIsNone(self.observe(140, 95)[0]["h"])
        self.assertIsNone(self.observe(145)[0]["h"])
        self.assertIsNone(self.observe(163, 145)[0]["h"])
        self.assertEqual(self.observe(175)[0]["h"], 1)
        self.assertIsNone(self.observe(190, a=2)[0]["h"])
        r, report = self.observe(220, a=2)
        self.assertEqual(r["a"], 2)
        self.assertEqual(report["revisions"], 1)

    def test_cached_partial_never_matures(self):
        self.assertIsNone(self.observe(3100, 95)[0]["h"])
        self.assertEqual(self.observe(3200)[0]["h"], 1)

    def test_final90_delay_and_duplicate_time(self):
        self.assertIsNone(self.observe(100, final90=True)[0]["h"])
        self.assertEqual(self.observe(135, final90=True)[0]["h"], 1)
        n = self.path.stat().st_size
        self.observe(135, final90=True)
        self.assertEqual(self.path.stat().st_size, n)
        self.assertTrue(self.observe(800, 140, final90=True)[1]["leagues"][0]["stale"])

    def forecast(self, hours, score=None, delay=0, priced=False, refresh=True):
        kickoff = START + timedelta(hours=delay)
        now = START - timedelta(hours=hours)
        m = dict(
            id="x",
            kind="live",
            recorded=(START - timedelta(days=3)).isoformat(),
            date="2026-12-10",
            league="A",
            trainedThrough="2026-11-30",
            kickoff=kickoff.isoformat(),
            p=P,
            result=score,
        )
        if priced:
            m.update(market=P, book="test", quotedAt=now.isoformat())
        d = dict(
            matches=[m],
            shadow=dict(
                version="1", forecasts={"x": {"Poisson": P, "Outro": [0.4, 0.3, 0.3]}}
            ),
        )
        return prospective.evaluate(d, now, refresh, self.path)

    def test_forecasts_are_paired_and_never_backfilled(self):
        self.forecast(36)
        self.forecast(34)
        self.forecast(25)
        self.forecast(24, priced=True)
        self.forecast(4)
        self.forecast(2)
        self.forecast(0.9)
        self.assertEqual(self.forecast(-4, "1 × 0", delay=1)["metrics"], [])
        report = self.forecast(-4, "1 × 0")
        self.assertEqual(
            report["counts"],
            {h: dict(recorded=1, settled=1) for h in ("24h", "1h", "early")},
        )
        self.assertEqual(len(report["market"]), 6)
        self.assertTrue(all(x["horizon"] == "24h" for x in report["market"]))
        self.assertEqual(report["metrics"][0]["n"], 1)
        self.assertEqual(report["events"], 7)
        rev = self.forecast(-5, "0 × 0")
        self.assertEqual(rev["events"], 10)
        self.assertEqual(len(journal.read_log(self.path)[0]), 10)
        self.assertEqual(self.forecast(-6, "0 × 0", refresh=False)["events"], 10)

    def test_missing_window_and_integrity(self):
        self.assertEqual(self.forecast(0.5)["events"], 0)
        self.forecast(1.5)
        self.path.write_text(self.path.read_text().replace("Poisson", "Outra"))
        with self.assertRaises(ValueError):
            self.forecast(-5, "1 × 1")

    def test_reschedule_is_opt_in(self):
        d = {}
        m = dict(
            id="x",
            recorded="10",
            kickoff="11",
            models={},
            trainedThrough="09",
            stale=False,
            version="1",
        )
        record(d, m)
        updated = dict(m, recorded="12", kickoff="16")
        record(d, updated)
        self.assertEqual(d["x"], [m])
        record(d, updated, rescheduled=True)
        self.assertEqual(d["x"], [m, updated])
        self.assertEqual(evaluate([(P, 0)])["rps"], 0.15625)

    def test_protocol_open_and_replication(self):
        e = dict(
            date="2027-02-01",
            league="L",
            predictions={"Poisson": P, "Histórico curto": P},
        )
        samples = [(e, 0)]
        report = prospective.protocol(samples, datetime(2027, 8, 18, tzinfo=UTC))
        self.assertNotIn("metrics", report["blocks"][0])
        report = prospective.protocol(samples, datetime(2027, 9, 2, tzinfo=UTC))
        self.assertEqual(report["blocks"][0]["n"], 1)
        self.assertFalse(report["review"])
        self.assertFalse(report["automatic"])
