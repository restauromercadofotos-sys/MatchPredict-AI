import json
import math
from datetime import datetime, UTC
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import journal as j
from multiples import analyze

NOW = datetime(2026, 7, 1, 12, tzinfo=UTC)
AFTER = datetime(2026, 7, 1, 21, tzinfo=UTC)


def games(n=2):
    return [
        dict(
            id=str(i),
            kind="live",
            date="2026-07-01",
            recorded="2026-07-01T11:30:00Z",
            kickoff="2026-07-01T16:00:00Z",
            home="H" + str(i),
            away="V" + str(i),
            p=[0.6, 0.25, 0.15],
            models={"Poisson": [0.6, 0.25, 0.15]},
            league="Liga",
            version="1.0",
            odds=[2.0, 3.0, 5.0],
            quotedAt="2026-07-01T11:40:00Z",
            book="teste",
        )
        for i in range(n)
    ]


class TestJournal(unittest.TestCase):
    def test_metrics(self):
        m = j.metrics(
            [
                dict(date=str(i), hit=y, p=0.25, odd=o)
                for i, (y, o) in enumerate([(1, 3), (0, 4), (0, 2), (1, None)])
            ]
        )
        self.assertEqual(m["priced"], 3)
        self.assertEqual(m["roi"], 0)
        self.assertEqual(m["drawdown"], 2)
        self.assertEqual(m["bins"][0]["y"], 0.5)
        self.assertAlmostEqual(m["brier"], 0.3125)
        self.assertAlmostEqual(m["loss"], -0.5 * math.log(0.1875))

    def test_lifecycle(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            g = games()
            batch = analyze(g, simulate=False)
            j.process(g, [batch], NOW, False, path)
            self.assertFalse(list(path.glob("*")))
            r = j.process(g, [batch], NOW, True, path)
            file = path / "2026-07-01.jsonl"
            before = file.read_bytes()
            self.assertGreater(r["recorded"], 0)
            j.process(g, [batch], NOW, True, path)
            self.assertEqual(before, file.read_bytes())
            g[0]["result"] = "1 × 0"
            self.assertFalse(j.process(g, [], AFTER, True, path)["settled"])
            g[1]["result"] = "3 × 2"
            final = j.process(g, [], AFTER, True, path)
            self.assertTrue(file.read_bytes().startswith(before))
            self.assertEqual(final["recorded"], final["settled"])
            self.assertEqual(final["live"]["strategy"][0]["roi"], 3)
            g[1]["result"] = "0 × 1"
            self.assertEqual(final, j.process(g, [], AFTER, True, path))
            file.write_bytes(before.replace(b"Liga", b"Outra Liga"))
            with self.assertRaises(ValueError):
                j.read_log(file)

    def test_capture(self):
        g = games()
        card = analyze(g, simulate=False)["ranking"][0]
        self.assertIsNone(j.capture(card, {x["id"]: x for x in g}, AFTER, g[0]["date"]))
        g[1]["book"] = "different"
        with self.assertRaises(ValueError):
            j.capture(card, {x["id"]: x for x in g}, NOW, g[0]["date"])

    def test_walk_forward(self):
        past = {"A": {d: 0 for d in range(80)}, "E": {d: 1 for d in range(79)}}
        self.assertIsNone(j.adaptive_choice(past))
        past["E"][79] = 1
        self.assertEqual(j.adaptive_choice(past), "E")
        data = [
            dict(x, kind="backtest", trainedThrough="2026-06-01", result="2 × 0")
            for x in games()
        ]
        report = j._backtest(data)[0]
        self.assertIsNone(report["summary"]["roi"])
        self.assertEqual(report["summary"]["hits"], 1)
