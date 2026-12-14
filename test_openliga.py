import unittest
from openliga import normalize


class TestLiga(unittest.TestCase):
    def test_regulation(self):
        game = dict(
            team1=dict(teamName="FC Arsenal"),
            team2=dict(teamName="Hull City"),
            matchDateTimeUTC="2026-12-14T20:00:00Z",
            matchID=1,
            matchIsFinished=True,
            matchResults=[
                dict(resultTypeKind="HalfTime", pointsTeam1=1, pointsTeam2=1),
                dict(resultTypeKind="After90Minutes", pointsTeam1=2, pointsTeam2=1),
            ],
        )
        rows = [dict(id="1", home="Arsenal FC", away="Hull City AFC")]
        result = normalize([game], rows)["1"]
        self.assertEqual((result["time"], result["h"], result["a"]), ("17:00", 2, 1))
        self.assertNotIn("h", normalize([dict(game, matchIsFinished=False)], rows)["1"])
        with self.assertRaises(ValueError):
            normalize([game, game], rows)
