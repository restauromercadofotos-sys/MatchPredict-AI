from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import context_feed as c

URL = "https://example.invalid/feed"
TEAM = "São Paulo FC"


class ContextTest(TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        for patch in (
            mock.patch.object(c, "CACHE", Path(td.name)),
            mock.patch.dict(c.os.environ, CONTEXT_URLS=URL),
            mock.patch.object(c, "build_opener"),
        ):
            self.http = patch.start()
            self.addCleanup(patch.stop)
        self.now = datetime.now(timezone.utc)
        self.opener = self.http.return_value.open
        self.sample = dict(
            team="Sao Paulo",
            type="Lesão",
            player="Atleta",
            date=self.now.isoformat(),
            status="Provável",
            source=URL,
        )

    def feed(self, rows):
        self.opener.return_value = BytesIO(json.dumps(rows).encode())

    def test_empty(self):
        with mock.patch.dict(c.os.environ, CONTEXT_URLS=""):
            self.assertEqual(c.collect([TEAM]), {TEAM: []})
            self.opener.assert_not_called()

    def test_filter(self):
        self.feed(
            [
                None,
                {},
                dict(self.sample, source="javascript:x"),
                dict(self.sample, date=(self.now + timedelta(hours=2)).isoformat()),
                dict(self.sample, date=(self.now - timedelta(days=8)).isoformat()),
                dict(self.sample, date="2025-01-01"),
                dict(self.sample, team="Outro"),
                dict(self.sample, status="Fictício"),
            ]
        )
        self.assertEqual(c.collect([TEAM])[TEAM], [])

    def test_merge(self):
        self.feed(
            [
                self.sample,
                dict(self.sample, source=URL + "/2", status="Confirmado"),
                dict(self.sample, player="Outro"),
            ]
        )
        events = c.collect([TEAM])[TEAM]
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["status"], "Confirmado")
        self.assertEqual(events[0]["source"], URL + "/2")

    def test_rss(self):
        titles = [
            "São Paulo | Atleta | Rumor de suspensão",
            "São Paulo nega lesão",
            "São Paulo e Santos têm desfalque",
            "São Paulo provável escalação",
        ]
        items = "".join(
            f"<item><title>{t}</title><pubDate>{format_datetime(self.now)}</pubDate>"
            f"<link>{URL}/{i}</link></item>"
            for i, t in enumerate(titles)
        )
        self.opener.return_value = BytesIO(
            f"<rss><channel>{items}</channel></rss>".encode()
        )
        events = c.collect([TEAM, "Santos"])[TEAM]
        self.assertEqual([e["status"] for e in events], ["Rumor", "Provável"])
        self.assertEqual(events[0]["player"], "Atleta")

    def test_cache(self):
        self.feed([self.sample])
        first = c.collect([TEAM])
        self.assertEqual(first, c.collect([TEAM]))
        self.opener.assert_called_once()
        self.opener.side_effect = TimeoutError()
        with mock.patch.object(c, "TTL", timedelta()):
            self.assertTrue(c.collect([TEAM])[TEAM][0]["stale"])

    def test_feed_isolation(self):
        self.opener.return_value = BytesIO(b"<!DOCTYPE root><rss/>")
        with mock.patch.object(c.sys, "stderr"):
            self.assertEqual(c.collect([TEAM])[TEAM], [])
        self.assertFalse(c.valid_url("https://example.invalid/feed?token=x"))
        self.assertFalse(c.valid_url("https://user:password@example.invalid/feed"))
