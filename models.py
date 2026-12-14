"""Modelos 1X2. O chamador delimita o histórico encerrado de uma liga."""

from collections import defaultdict
from datetime import date
from itertools import groupby
import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax, pdtr


def _solve(loss, x, bounds=None):
    result = minimize(
        loss,
        x,
        method="L-BFGS-B",
        jac=True,
        bounds=bounds,
        options={"maxiter": 300, "ftol": 1e-10},
    )
    if not result.success or not np.isfinite(result.fun):
        raise ArithmeticError(result.message)
    return result.x


def _online(rows):
    ratings = defaultdict(float)
    margins = defaultdict(float)
    games = defaultdict(int)

    def features(home, away):
        return [
            1.0,
            (ratings[home] - ratings[away]) / 100,
            margins[home] / (5 + games[home]) - margins[away] / (5 + games[away]),
        ]

    X, y = [], []
    for _, block in groupby(rows, key=lambda r: r["date"]):
        changes = []
        for row in block:
            i, j = row["home"], row["away"]
            diff = row["h"] - row["a"]
            X.append(features(i, j))
            y.append(0 if diff > 0 else 2 if diff < 0 else 1)
            expected = 1 / (1 + 10 ** ((ratings[j] - ratings[i] - 60) / 400))
            delta = 20 * (1 - y[-1] / 2 - expected)
            changes.extend([(i, delta, diff), (j, -delta, -diff)])
        for team, delta, diff in changes:
            ratings[team] += delta
            margins[team] += diff
            games[team] += 1

    X = np.asarray(X)
    Y = np.eye(3)[y]
    freq = (Y.sum(axis=0) + 1) / (len(X) + 3)
    # Davidson: estima a propensão ao empate nas diferenças pré-jogo.
    odds = (X[:, 1] * 100 + 60) * math.log(10) / 800

    def draw_loss(t):
        scores = np.column_stack((odds, np.full(len(X), t[0]), -odds))
        logp = log_softmax(scores, axis=1)
        return -np.sum(Y * logp) + t[0] ** 2 / 2, [
            np.sum(np.exp(logp[:, 1]) - Y[:, 1]) + t[0]
        ]

    tie = _solve(draw_loss, [0])[0]

    def logistic_loss(w):
        lp = log_softmax(X @ w.reshape(3, 3), axis=1)
        grad = (X.T @ (np.exp(lp) - Y)).ravel() + w
        return -np.sum(Y * lp) + w @ w / 2, grad

    coef = _solve(logistic_loss, np.zeros(9)).reshape(3, 3)

    def forecast(i, j):
        x = np.array(features(i, j))
        s = (x[1] * 100 + 60) * math.log(10) / 800
        return {
            "Frequência": freq.tolist(),
            "Elo": softmax([s, tie, -s]).tolist(),
            "Logística": softmax(x @ coef).tolist(),
        }

    return forecast


def _score_probs(lam, mu, rho):
    # Com médias <=5, a massa omitida por marginal é menor que 1e-19.
    k = np.arange(40)
    ph = np.exp(-lam) * np.cumprod(np.r_[1.0, lam / k[1:]])
    pa = np.exp(-mu) * np.cumprod(np.r_[1.0, mu / k[1:]])
    shift = rho * lam * mu * math.exp(-lam - mu)
    p = np.array(
        [
            ph[1:] @ pdtr(k[:-1], mu) + shift,
            ph @ pa - 2 * shift,
            pa[1:] @ pdtr(k[:-1], lam) + shift,
        ]
    )
    return (p / p.sum()).tolist()


def _goals(rows):
    teams = {
        t: n
        for n, t in enumerate(sorted({r[k] for r in rows for k in ("home", "away")}))
    }
    n = len(teams)
    home, away = [np.array([teams[r[k]] for r in rows]) for k in ("home", "away")]
    h, a = [np.array([r[k] for r in rows]) for k in ("h", "a")]
    days = np.array([date.fromisoformat(r["date"]).toordinal() for r in rows])
    weights = np.exp2((days - days.max()) / 365.0)
    cap = math.log(5.0)
    low = (h <= 1) & (a <= 1)

    def loss(x):
        # Interceptos de gols em casa e fora, ataque, fragilidade defensiva, rho.
        u = x[0] + x[2 + home] + x[2 + n + away]
        v = x[1] + x[2 + away] + x[2 + n + home]
        l, m = np.exp(np.minimum(u, cap)), np.exp(np.minimum(v, cap))
        c = low * np.where(h == 0, l, -1.0) * np.where(a == 0, m, -1.0)
        tau = 1 - x[-1] * c
        objective = weights @ (
            l + m - h * np.minimum(u, cap) - a * np.minimum(v, cap) - np.log(tau)
        )
        correction = x[-1] * c / tau
        du = weights * (l - h + (h == 0) * correction) * (u < cap)
        dv = weights * (m - a + (a == 0) * correction) * (v < cap)
        attack = np.bincount(home, du, n) + np.bincount(away, dv, n)
        defense = np.bincount(away, du, n) + np.bincount(home, dv, n)
        grad = np.r_[du.sum(), dv.sum(), attack, defense, weights @ (c / tau)]
        return objective + 2 * (x @ x), grad + 4 * x

    limits = [(None, None)] * (2 * n + 2)
    poisson = _solve(loss, np.zeros(2 * n + 3), limits + [(0.0, 0.0)])
    dc = _solve(loss, poisson.copy(), limits + [(-0.19, 0.039)])

    def forecast(i, j):
        def rate(x, side, attacker, defender):
            u = x[side]
            if attacker in teams:
                u += x[2 + teams[attacker]]
            if defender in teams:
                u += x[2 + n + teams[defender]]
            return math.exp(min(u, cap))

        return {
            name: _score_probs(rate(x, 0, i, j), rate(x, 1, j, i), x[-1])
            for name, x in [("Poisson", poisson), ("Dixon-Coles", dc)]
        }

    return forecast


def fit(rows):
    """Recebe somente partidas encerradas e retorna predict(mandante, visitante)."""
    rows = sorted(rows, key=lambda r: r["date"])
    if not rows:
        raise ValueError("Sem histórico para treinamento")
    for row in rows:
        if row["home"] == row["away"] or any(
            type(row[k]) is not int or row[k] < 0 for k in ("h", "a")
        ):
            raise ValueError("Partida ou placar inválido")
    online, goals = _online(rows), _goals(rows)

    def predict(home, away):
        if home == away:
            raise ValueError("Times idênticos")
        return {**online(home, away), **goals(home, away)}

    return predict
