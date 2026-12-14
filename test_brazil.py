import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import brazil

HTML = """<table><tr><th>Local</th><th>Resultado</th><th>Visitante</th>
<th>Fecha</th><th>Hora</th></tr><tr><td>Flamengo (C)</td><td>0 – 1</td>
<td>Santos</td><td rowspan="2">2 de diciembre</td><td>21:30</td></tr>
<tr><td>Bahia</td><td>–</td><td>Remo</td><td></td></tr></table>"""


class TestBrazil(unittest.TestCase):
    def test_regular_time(self):
        first, second = brazil.parse(HTML, "A", 2026)
        self.assertEqual(first["home"], "Flamengo")
        self.assertEqual(first["kickoff"], "2026-12-03T00:30:00+00:00")
        self.assertEqual((first["h"], first["a"]), (0, 1))
        self.assertEqual(second["date"], "2026-12-02")
        self.assertIsNone(second["kickoff"])
        self.assertIsNone(second["h"])
        with self.assertRaises(ValueError):
            brazil.validate([second], [first, second])

    def test_cache(self):
        with TemporaryDirectory() as d, patch.object(
            brazil, "CACHE", Path(d)
        ), patch.object(brazil, "fetch", return_value=HTML):
            recorded = brazil.load(True)
            self.assertEqual(brazil.load(False), recorded)
            self.assertEqual(len(recorded), 2)
            meta = Path(d) / "sources.json"
            meta.write_text("{}")
            with patch.object(
                brazil, "fetch", side_effect=OSError("indisponível")
            ) as failure:
                with patch("builtins.print"):
                    self.assertEqual(brazil.load(True), recorded)
                    self.assertTrue(failure.called)

    def test_regular_seasons(self):
        leagues = brazil.load(False)
        for division in "AB":
            matches = leagues["Brasileirão Série " + division]
            self.assertEqual(len(matches), len(set(g["id"] for g in matches)))
            for year in ("2025", "2026"):
                season = [g for g in matches if g["date"].startswith(year)]
                self.assertEqual(len(season), 380)
                self.assertEqual(len({g["home"] for g in season}), 20)
                self.assertTrue(
                    all(g["h"] is not None and g["a"] is not None for g in season)
                )
