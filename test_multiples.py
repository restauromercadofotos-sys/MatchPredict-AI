"""Contraprovas independentes do ranqueamento e da integração numérica."""

import itertools
import math
import unittest

from multiples import analyze, correlation, wilson


def game(i, p=(0.5, 0.25, 0.25), **kw):
    return dict(
        id=str(i),
        home=f"M{i}",
        away=f"V{i}",
        league=f"L{i%3}",
        date="2026-12-14",
        p=p,
        **kw,
    )


def leader(result, strategy):
    return next(x for x in result["ranking"] if x["ranks"].get(strategy) == 1)


class EngineTest(unittest.TestCase):
    def test_full_space(self):
        games = [
            game(i, (0.59 - i * 0.02, 0.21, 0.20 + i * 0.02), odds=[1.95, 4.5, 4.3])
            for i in range(5)
        ]
        actual = analyze(games, simulate=False)
        expected = []
        for k in range(2, 6):
            for subset in itertools.combinations(games, k):
                for outcomes in itertools.product(range(3), repeat=k):
                    p = math.prod(m["p"][j] for m, j in zip(subset, outcomes))
                    odd = math.prod(m["odds"][j] for m, j in zip(subset, outcomes))
                    expected.append((p, p * odd - 1))
        self.assertEqual(len(expected), actual["evaluated"])
        self.assertEqual(str(len(expected)), actual["possible"])
        self.assertEqual(actual["method"], "exact")
        self.assertAlmostEqual(max(p for p, _ in expected), leader(actual, "A")["p"])
        self.assertAlmostEqual(max(ev for _, ev in expected), leader(actual, "B")["ev"])
        self.assertEqual(
            len({str(x["legs"]) for x in actual["ranking"]}), len(actual["ranking"])
        )
        self.assertIn(1, [leg["outcome"] for leg in leader(actual, "E")["legs"]])
        for x in actual["ranking"]:
            self.assertAlmostEqual(x["fair"] * x["p"], 1)
            self.assertAlmostEqual(x["risk"] + x["p"], 1)
            self.assertAlmostEqual(x["ev"], x["odd"] * x["p"] - 1)
            self.assertIsNone(x["mc"])
            self.assertTrue(0 < x["concentration"] <= 1)
            for leg in x["legs"]:
                m = games[int(leg["id"])]
                j = leg["outcome"]
                self.assertAlmostEqual(leg["withoutP"] * m["p"][j], x["p"])
                self.assertAlmostEqual(
                    (1 + leg["withoutEV"]) * m["odds"][j] * m["p"][j], 1 + x["ev"]
                )

    def test_shared_draws(self):
        actual = analyze([game(0), game(1)], adaptive="A")
        self.assertEqual(actual, analyze([game(1), game(0)], adaptive="A"))
        self.assertEqual(actual["simulations"], 100000)
        self.assertEqual(leader(actual, "I"), leader(actual, "A"))
        self.assertAlmostEqual(leader(actual, "A")["correlation"], 1.0)
        self.assertAlmostEqual(sum(x["mc"] for x in actual["ranking"]), 1.0)
        for x in actual["ranking"]:
            self.assertAlmostEqual(x["mc"], x["p"], delta=0.006)
            self.assertLessEqual(x["interval"][0], x["mc"])
            self.assertGreaterEqual(x["interval"][1], x["mc"])
            self.assertIsNone(x["odd"])
            self.assertIsNone(x["ev"])
            self.assertFalse(set(x["strategies"]) & set("BCFH"))
        self.assertLess(wilson(0, 100000)[1], 0.00004)

    def test_correlation(self):
        probs = [(0.5, 0.25, 0.25)] * 4
        a = ((0, 0), (1, 0))
        self.assertAlmostEqual(correlation(a, ((2, 0), (3, 0)), probs), 0)
        self.assertAlmostEqual(correlation(a, ((0, 0), (2, 0)), probs), 1 / 3)
        self.assertAlmostEqual(
            correlation(a, ((0, 1), (2, 0)), probs), -math.sqrt(1 / 21)
        )

    def test_eligibility(self):
        self.assertEqual(analyze([])["ranking"], [])
        self.assertEqual(
            analyze([game(0), game(0), game(1, stale=True)])["ranking"], []
        )
        self.assertEqual(analyze([game(0), dict(game(1), away="m0")])["ranking"], [])
        for m in [
            game(0, (1, 0, 0)),
            game(0, (0.5, 0.3, 0.4)),
            game(0, odds=[2.0, 1.0, 3.0]),
            game(0, odds=[2.0, math.nan, 3.0]),
        ]:
            with self.assertRaises(ValueError):
                analyze([m, game(1)])
        with self.assertRaises(ValueError):
            analyze([game(0), game(0, (0.4, 0.3, 0.3))])

    def test_stress(self):
        games = [
            game(
                i,
                odds=[2.1, 3.5, 3.5],
                models={"alternate": [0.4, 0.3, 0.3]},
                stats=[{"n": 20}] * 2,
            )
            for i in range(2)
        ]
        result = analyze(games)
        self.assertAlmostEqual(leader(result, "B")["stress"], 0.16)
        self.assertAlmostEqual(leader(result, "H")["p"], 0.25)
        self.assertFalse(any("C" in row["strategies"] for row in result["ranking"]))
        self.assertTrue(any("F" in row["strategies"] for row in result["ranking"]))

    def test_large(self):
        result = analyze([game(i) for i in range(21)])
        self.assertEqual(result["method"], "beam")
        self.assertEqual(result["simulations"], 1000000)
        self.assertLess(result["evaluated"], int(result["possible"]))
        self.assertEqual(
            set(len(x["legs"]) for x in result["ranking"]), set(range(2, 21))
        )
        self.assertTrue(
            all(
                len({leg["id"] for leg in x["legs"]}) == len(x["legs"])
                for x in result["ranking"]
            )
        )
