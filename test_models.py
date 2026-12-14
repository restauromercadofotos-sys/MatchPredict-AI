import unittest
from unittest.mock import patch

import numpy as np
from scipy.optimize import check_grad
from scipy.stats import skellam

import models


class TestModels(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(home=i, away=j, h=h, a=a, date=f"2025-02-{day:02d}")
            for day, i, j, h, a in [
                (1, "A", "B", 1, 0),
                (1, "C", "D", 0, 1),
                (3, "A", "C", 1, 1),
                (3, "D", "B", 0, 0),
                (9, "B", "A", 0, 3),
                (9, "C", "D", 2, 4),
            ]
        ]

    def test_fit(self):
        predict = models.fit(self.rows)
        for teams in [("A", "B"), ("E", "B"), ("F", "G")]:
            predictions = predict(*teams)
            self.assertEqual(
                set(predictions),
                {"Frequência", "Elo", "Poisson", "Dixon-Coles", "Logística"},
            )
            for probabilities in predictions.values():
                self.assertEqual(len(probabilities), 3)
                self.assertTrue(all(0 < p < 1 for p in probabilities))
                self.assertAlmostEqual(sum(probabilities), 1.0)
        self.assertGreater(predict("A", "B")["Elo"][0], predict("B", "A")["Elo"][0])
        self.assertGreater(
            predict("A", "B")["Poisson"][0], predict("B", "A")["Poisson"][0]
        )
        self.assertGreater(predict("E", "F")["Elo"][0], predict("E", "F")["Elo"][2])

    def test_invalid(self):
        for rows in ([], [dict(self.rows[0], h=None)], [dict(self.rows[0], home="B")]):
            with self.assertRaises(ValueError):
                models.fit(rows)
        with self.assertRaises(ValueError):
            models.fit(self.rows)("A", "A")

    def test_same_day_order(self):
        one = models.fit(self.rows)("C", "A")
        two = models.fit(reversed(self.rows))("C", "A")
        for key in one:
            np.testing.assert_allclose(one[key], two[key], atol=1e-7)

    def test_score_probs(self):
        ref = skellam(2.8, 1.6)
        p = models._score_probs(2.8, 1.6, 0)
        np.testing.assert_allclose(p, [ref.sf(0), ref.pmf(0), ref.cdf(-1)], atol=1e-13)
        self.assertGreater(models._score_probs(2.8, 1.6, -0.1)[1], p[1])
        for rho in [-0.19, 0.039]:
            self.assertTrue(min(models._score_probs(5.0, 5.0, rho)) > 0)

    def test_gradients(self):
        original = models._solve

        def checked(loss, x, bounds=None):
            test_point = np.linspace(0.2, -0.1, len(x))
            err = check_grad(lambda v: loss(v)[0], lambda v: loss(v)[1], test_point)
            self.assertLess(err, 1e-5)
            return original(loss, x, bounds)

        with patch.object(models, "_solve", checked):
            models.fit(self.rows)


if __name__ == "__main__":
    unittest.main()
