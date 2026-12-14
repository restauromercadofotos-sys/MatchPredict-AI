import unittest
from unittest.mock import patch
import wiki


class WikiTest(unittest.TestCase):
    def test_merged_date_zone_and_undecided_score(self):
        rows = wiki.parse(
            "it.1",
            """
          <th>Visitante</th><th>Fecha</th></tr>
          <tr><td>Atalanta</td><td>1 – 0</td><td>Genoa</td><td>Campo</td>
          <td rowspan="2">14 de diciembre</td><td>18:30</td></tr>
          <tr><td>Juventus</td><td>v.s.</td><td>Monza</td><td>Campo</td>
          <td>20:45</td></tr></table>""",
        )
        first = rows["Atalanta BC", "Genoa CFC"]
        self.assertEqual(first["time"], "14:30")
        self.assertEqual((first["h"], first["a"]), (1, 0))
        second = rows["Juventus FC", "AC Monza"]
        self.assertEqual(second["time"], "16:45")
        self.assertNotIn("h", second)

    def test_cross_season_integrity(self):
        data = {
            "es.1": [
                dict(home="Getafe CF", away="Valencia CF", h=None, a=None, date=d)
                for d in ("2025-10-01", "2026-10-01")
            ]
        }
        with patch.object(
            wiki,
            "read",
            return_value=dict(rows=[["Getafe CF", "Valencia CF", dict(h=1, a=2)]]),
        ):
            wiki.enrich(data, False)
        self.assertIsNone(data["es.1"][0]["h"])
        self.assertEqual(data["es.1"][1]["a"], 2)

    def test_score_not_clock(self):
        source = "<td>Roma-Milan</td><td>18:30</td><td>Inter-Como</td><td>1-2</td>"
        self.assertEqual(
            wiki.parse("it.results", source),
            {("FC Internazionale Milano", "Como 1907"): {"h": 1, "a": 2}},
        )
