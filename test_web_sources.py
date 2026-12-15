import json
from datetime import datetime, UTC, timedelta
from unittest import TestCase
from unittest.mock import patch
import web_sources as w

NOW = datetime(2026, 12, 15, 15, tzinfo=UTC)


class Web(TestCase):
    def test_teams(self):
        self.assertEqual(w.resolve("Arsenal", ["Arsenal FC"]), "Arsenal FC")
        self.assertIsNone(w.resolve("Arsenal", ["Arsenal FC", "Arsenal AFC"]))
        self.assertIsNone(w.resolve("Arsenal", ["Arsenal de Sarandí"]))
        with self.assertRaises(ValueError):
            w.parse("wpl", "<p>Incomplete</p>", {}, NOW)

    def test_injury_reference_is_not_a_confirmed_absence(self):
        rows = """<table><tr><th>Name</th><th>Inj. Date</th><th>Ret. Date</th><th>Source</th></tr>
  <tr><td>Alpha</td><td rowspan="2">4 December 2026</td><td>5 December 2026</td><td>Clube</td></tr>
  <tr><td>Bravo</td><td></td><td>Clube</td></tr>
  <tr><td>Charlie</td><td>16 December 2026</td><td></td><td>Clube</td></tr></table>"""
        notes = w.parse("FC_Barcelona", rows, {}, NOW)
        self.assertEqual([x["player"] for x in notes], ["Bravo"])
        self.assertEqual(notes[0]["date"], "2026-12-04")
        self.assertEqual(notes[0]["status"], "Contexto")

    def test_html_selects_dated_links_only(self):
        links = """<a href="/noticias/futebol/nota"><span>14/12/26</span><strong>Boletim médico</strong></a>
  <a href="/noticias/futebol/sub"><span>14/12/26</span>Sub-20</a>
  <a href="/noticias/futebol/fut"><span>20/12/26</span>Boletim médico</a>
  <a href="//example.net/noticias/futebol/falso">15/12/26 Boletim médico</a>"""
        self.assertEqual([x["type"] for x in w.parse("fla", links, {}, NOW)], ["Lesão"])

    def test_firecrawl_loopback(self):
        with patch.object(w, "build_opener") as opener:
            resp = opener.return_value.open.return_value.__enter__.return_value
            resp.read.return_value = json.dumps(
                dict(success=True, data=dict(rawHtml="<main/>"))
            ).encode()
            self.assertEqual(w.get(w.SOURCES["fla"][1], True), "<main/>")
            req = opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url, "http://127.0.0.1:3002/v2/scrape")
            self.assertEqual(json.loads(req.data)["formats"], ["rawHtml"])
            with self.assertRaises(ValueError):
                w.get("https://example.com", True)
            resp.read.return_value = (
                b'{"success":true,"data":{"metadata":{"statusCode":403}}}'
            )
            with self.assertRaises(ValueError):
                w.get(w.SOURCES["fla"][1], True)

    def test_expiry(self):
        with patch.dict(w.SOURCES, {"fla": w.SOURCES["fla"]}, clear=True), patch.object(
            w, "get", side_effect=TimeoutError
        ) as api:

            def collect(hours):
                return w.batch(
                    {
                        "fla": dict(
                            at=(datetime.now(UTC) - timedelta(hours=hours)).isoformat(),
                            url=w.SOURCES["fla"][1],
                            stale=False,
                            rows=[],
                        )
                    },
                    {},
                )

            self.assertFalse(collect(1)["fla"]["stale"])
            api.assert_not_called()
            self.assertTrue(collect(9)["fla"]["stale"])
            self.assertFalse(collect(26))

    def test_tenure_needs_two_dated_records(self):
        from signals import coach_tenure

        m = dict(home="A", away="B")
        profile = dict(
            coach="T",
            at=NOW.isoformat(),
            url=w.SOURCES["wpl"][1],
            appointed="2026-12-12",
            stale=False,
        )
        self.assertIsNone(coach_tenure(m, {"A": profile}, NOW))
        pair = {"A": profile, "B": dict(profile, appointed="2026-12-10")}
        self.assertEqual(coach_tenure(m, pair, NOW)["values"], [3, 5])
        self.assertIsNone(coach_tenure(m, pair, NOW + timedelta(days=1)))
        pair["B"]["appointed"] = "2026-12-17"
        self.assertIsNone(coach_tenure(m, pair, NOW))
