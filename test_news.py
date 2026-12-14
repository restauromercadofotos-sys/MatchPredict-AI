import unittest
from datetime import datetime, timezone
import news

NOW = datetime(2026, 12, 14, 3, tzinfo=timezone.utc)


class NewsTests(unittest.TestCase):
    def test_clubs(self):
        for name in [
            "Atlético Mineiro",
            "Bahia",
            "São Paulo",
            "Remo",
            "Sport Recife",
            "Chapecoense",
            "Hull City AFC",
            "Tottenham Hotspur FC",
        ]:
            self.assertIn(news.identify(name), news.CLUBS)
        self.assertEqual(
            news.collect(["Athletico Paranaense"]), {"Athletico Paranaense": []}
        )

    def test_rss(self):
        rows = [
            ("Provável escalação", 12, "atletico.com.br"),
            ("Escalação", 11, "atletico.com.br"),
            ("Lesão", 13, "outro.site"),
            ("Desfalque", 2, "atletico.com.br"),
            ("Suspenso sub-20", 13, "atletico.com.br"),
            ("Retorna aos treinos", 15, "atletico.com.br"),
        ]
        xml = "".join(
            f"<item><title>{s}</title><link>https://{host}/materia-{d}/</link><pubDate>2026-12-{d:02}T01:00:00Z</pubDate></item>"
            for s, d, host in rows
        )
        (item,) = news.read_feed(
            f"<rss><channel>{xml}</channel></rss>".encode(),
            "Atlético Mineiro",
            news.CLUBS["Atlético-MG"],
            NOW,
            NOW,
        )
        self.assertEqual(item["type"], "Escalação")
        self.assertEqual(item["status"], "Provável")
        self.assertIsNone(item["player"])
        self.assertNotIn("Provável escalação", item["detail"])

    def test_sitemap(self):
        raw = (
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(
                f"<url><loc>https://www.wearehullcity.co.uk/news/2026/december/12/{s}/</loc></url>"
                for s in [
                    "match-preview-team-h",
                    "match-preview-team-h",
                    "wsl-line-up",
                    "team-news-academy",
                ]
            )
            + "</urlset>"
        )
        (item,) = news.read_feed(
            raw.encode(), "Hull City", news.CLUBS["Hull City"], NOW, NOW
        )
        self.assertEqual(item["date"], "2026-12-12")
        self.assertEqual(item["type"], "Pré-jogo")

    def test_rejected_xml(self):
        with self.assertRaises(ValueError):
            news.read_feed(
                b"<!DOCTYPE rss><rss><channel/></rss>",
                "Bahia",
                news.CLUBS["Bahia"],
                NOW,
                NOW,
            )
