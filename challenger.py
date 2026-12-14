"""Comparação temporal dos modelos candidatos. Não muda as previsões publicadas."""

import numpy as np
from scipy.optimize import minimize
from scipy.stats import t
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

BASE = ("Frequência", "Elo", "Logística", "Poisson", "Dixon-Coles")
CANDIDATES = ("Poisson", "Gradient Boosting", "Ensemble")
WARMUP = 400


def _weights(prob, y):
    """Empilha previsões históricas fora da amostra no simplex."""
    selected = prob[np.arange(len(y)), :, y]
    x0 = np.full(len(BASE), 1 / len(BASE))

    def objective(w):
        mix = np.maximum(selected @ w, 1e-15)
        return -np.log(mix).mean(), -(selected / mix[:, None]).mean(axis=0)

    result = minimize(
        objective,
        x0,
        method="SLSQP",
        jac=True,
        bounds=[(0.0, 1.0)] * len(BASE),
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
        options={"ftol": 1e-10},
    )
    if not result.success:
        raise ArithmeticError(result.message)
    w = np.clip(result.x, 0, 1)
    return w / w.sum()


def _folds(prob, y, months):
    """Exclui o próprio mês dos dois ajustes, inclusive da seleção de pesos."""
    features = prob[:, :, :2].reshape(len(y), -1)
    for month in np.unique(months):
        train = months < month
        test = months == month
        if train.sum() < WARMUP or len(np.unique(y[train])) < 3:
            continue
        model = HistGradientBoostingClassifier(
            max_iter=40,
            max_leaf_nodes=5,
            min_samples_leaf=40,
            learning_rate=0.05,
            l2_regularization=2.0,
            random_state=13,
            early_stopping=False,
        )
        model.fit(features[train], y[train])
        weights = _weights(prob[train], y[train])
        yield test, np.stack(
            [
                prob[test, BASE.index("Poisson")],
                model.predict_proba(features[test]),
                np.einsum("nmc,m->nc", prob[test], weights),
            ]
        )


def _metrics(league, months, preds, y):
    """Diferenças pareadas mensais, com peso igual por mês para a triagem."""
    losses = -np.log(np.maximum(preds[:, np.arange(len(y)), y], 1e-15))
    briers = ((preds - np.eye(3)[y]) ** 2).sum(axis=2).mean(axis=1)
    by_month = np.array(
        [losses[:, months == month].mean(axis=1) for month in np.unique(months)]
    )
    count = len(by_month)
    for i, name in enumerate(CANDIDATES):
        delta = by_month[:, i] - by_month[:, 0]
        wins = int((delta < 0).sum())
        upper = None
        if i and count >= 2:
            upper = float(
                delta.mean()
                + t.ppf(0.975, count - 1) * delta.std(ddof=1) / np.sqrt(count)
            )
        eligible = (
            upper is not None
            and len(y) >= 500
            and count >= 8
            and wins >= 0.6 * count
            and upper < 0
            and losses[i].mean() < losses[0].mean()
            and briers[i] < briers[0]
        )
        yield dict(
            league=league,
            model=name,
            n=len(y),
            months=count,
            wins=wins,
            accuracy=float((preds[i].argmax(axis=1) == y).mean()),
            brier=float(briers[i]),
            loss=float(losses[i].mean()),
            upperDelta=upper,
            eligible=bool(eligible),
        )


def evaluate_challengers(matches):
    rows = sorted(
        (m for m in matches if m["kind"] == "backtest" and m.get("result")),
        key=lambda m: (m["date"], m["id"]),
    )
    report = dict(version="1.0", metrics=[], weights={}, cutoff=None)
    if not rows:
        return report
    if len({m["id"] for m in rows}) != len(rows):
        raise ValueError("Duplicata no backtest")
    if any(m["trainedThrough"][:7] >= m["date"][:7] for m in rows):
        raise ValueError("Previsão com treino no mês de teste ou posterior")
    prob = np.array([[m["models"][k] for k in BASE] for m in rows], dtype=float)
    if (
        prob.shape != (len(rows), len(BASE), 3)
        or not np.isfinite(prob).all()
        or (prob < 0).any()
        or not np.allclose(prob.sum(axis=2), 1, rtol=1e-8)
    ):
        raise ValueError("Probabilidades inválidas no backtest")
    scores = [tuple(map(int, m["result"].split("×"))) for m in rows]
    y = np.array([0 if h > a else 2 if h < a else 1 for h, a in scores])
    months = np.array([m["date"][:7] for m in rows])
    leagues = np.array([m["league"] for m in rows])
    with threadpool_limits(limits=1):
        folds = list(_folds(prob, y, months))
        if not folds:
            return report
        valid = np.logical_or.reduce([mask for mask, _ in folds])
        predictions = np.concatenate([p for _, p in folds], axis=1)
        for league in ["Todas", *np.unique(leagues[valid]).tolist()]:
            subset = valid if league == "Todas" else valid & (leagues == league)
            report["metrics"].extend(
                _metrics(
                    league, months[subset], predictions[:, subset[valid]], y[subset]
                )
            )
        last = months[-1]
        report["cutoff"] = str(last)
        report["weights"] = dict(
            zip(BASE, _weights(prob[months < last], y[months < last]).tolist())
        )
    return report
