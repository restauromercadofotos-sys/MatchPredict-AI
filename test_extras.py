from datetime import datetime, timezone
from unittest import TestCase
from unittest.mock import patch
import extras

NOW = datetime(2026, 8, 15, 20, 0, tzinfo=timezone.utc)
M = dict(id="b1", home="São Paulo FC", away="CR Flamengo", kickoff=NOW.isoformat())
F = dict(
    fixture=dict(id=12, date="2026-08-15T17:00:00-03:00", status=dict(short="NS")),
    teams=dict(home=dict(id=1, name="Sao Paulo"), away=dict(id=2, name="Flamengo")),
)
XI = dict(
    team=dict(id=1),
    startXI=[dict(player=dict(id=i, name=f"Nome {i}")) for i in range(1, 12)],
)
INJ = [
    dict(
        team=dict(id=1),
        fixture=dict(id=12),
        player=dict(id=i, type=t, name=f"Nome {i}"),
    )
    for i, t in [(1, "Missing Fixture"), (12, "Questionable"), (13, "Missing Fixture")]
]


class TestExtras(TestCase):
    def test_permissions(self):
        with patch.dict(
            "os.environ", {"API_FOOTBALL_KEY": "sample"}, clear=True
        ), patch("extras.Client") as client:
            self.assertEqual(extras.collect([M]), {})
            client.assert_not_called()

    def test_join(self):
        self.assertEqual(list(extras.join([M], [F])), [(M, F)])
        self.assertFalse(list(extras.join([M], [F, F])))
        self.assertFalse(list(extras.join([dict(M, away="B")], [F])))
        self.assertFalse(
            list(extras.join([dict(M, kickoff="2026-08-15T20:01:00+00:00")], [F]))
        )

    def test_consistency(self):
        events = extras.details(M, F, INJ * 2, [XI], NOW)[M["home"]]
        self.assertEqual(
            [e["type"] for e in events], ["Escalação", "Disponibilidade", "Desfalque"]
        )
        self.assertEqual(events[1]["status"], "Não verificado")
        self.assertEqual(
            extras.details(M, F, [], [dict(XI, startXI=XI["startXI"][:-1])], NOW), {}
        )

    @patch.dict(
        "os.environ", {"API_FOOTBALL_KEY": "sample", "API_FOOTBALL_PUBLISH": "yes"}
    )
    @patch("extras.datetime")
    @patch("extras.Client.get")
    def test_collect(self, get, dt):
        dt.now.return_value = NOW
        get.side_effect = [[F], INJ, [XI]]
        result = extras.collect([M])
        self.assertEqual(len(result["b1"][M["home"]]), 3)
        self.assertNotIn("sample", str(result))
        get.side_effect = OSError()
        self.assertEqual(extras.collect([M]), {})
