"""Avaliação mensal em paralelo, sem alterar o modelo ou o diário em produção."""

from datetime import datetime, UTC
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax, i0e, i1e
from scipy.stats import skellam, poisson
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

from challenger import BASE, WARMUP, _weights

VERSION = "1.0"
SP = ZoneInfo("America/Sao_Paulo")
REF = BASE.index("Poisson")
ALT = BASE.index("Logística")


def _prob(lam, mu):
    h = skellam.sf(0, lam, mu)
    a = skellam.cdf(-1, lam, mu)
    return np.column_stack((h, 1 - h - a, a))


def rates(prob):
    """Recupera médias independentes a partir do 1X2 Poisson pelo método de Newton."""
    p = np.atleast_2d(np.asarray(prob, dtype=float))
    if p.shape[1] != 3 or not (p > 0).all() or not np.allclose(p.sum(1), 1, rtol=1e-8):
        raise ValueError("Probabilidades Poisson inválidas")
    x, y = np.ones((2, len(p)))
    for _ in range(40):
        residual = _prob(x, y) - p
        if np.max(np.abs(residual)) < 1e-9:
            if np.maximum(x, y).max() > 5.00001:
                break
            return np.column_stack((x, y))
        # Jacobiano analítico P(empate) na diagonal e -P(diferença de 1) fora dela.
        z = 2 * np.sqrt(x * y)
        scale = np.exp(z - x - y)
        d, b = i0e(z) * scale, i1e(z) * scale
        det = d * d - b * b
        u, v = residual[:, 0], residual[:, 2]
        dx = (d * u + b * np.sqrt(x / y) * v) / det
        dy = (d * v + b * np.sqrt(y / x) * u) / det
        x = np.clip(x - dx, x * 0.25, 10.0)
        y = np.clip(y - dy, y * 0.25, 10.0)
    raise ValueError("1X2 incompatível com as taxas do Poisson de referência")


def entrants(rows, history):
    """Entrada observada na divisão, somente após um turno duplo completo."""

    def season(m):
        return int(m["date"][:4]) - int(
            not m["league"].startswith("Brasileirão") and m["date"][5:7] < "07"
        )

    fixtures = {}
    for m in history:
        fixtures.setdefault((m["league"], season(m)), set()).add((m["home"], m["away"]))
    previous = {}
    for (league, year), pairs in fixtures.items():
        teams = {h for h, a in pairs}
        if len(teams) in (18, 20) and pairs == {
            (h, a) for h in teams for a in teams if a != h
        }:
            previous[league, year + 1] = teams
    features = []
    for m in rows:
        league = m["league"]
        year = season(m)
        teams = previous.get((league, year))
        active = set()
        if teams:
            for side in ("home", "away"):
                if m[side] not in teams:
                    active.update(
                        [(side,), (side, league), (side, league, year, m[side])]
                    )
        features.append(active)
    cols = sorted(set().union(*features))
    return np.array([[c in f for c in cols] for f in features], dtype=float)


def _calibrate(p, labels, leagues, train, test, design=None):
    # Interceptos logísticos globais e desvios por liga, com pooling parcial.
    centers = np.unique(leagues[train])
    if design is None:
        design = np.column_stack((np.ones(len(p)), leagues[:, None] == centers))
    x = design[train]
    target = np.eye(3)[labels]
    logp = np.log(p)

    def loss(w):
        w = w.reshape(-1, 3)
        lp = log_softmax(logp[train] + x @ w, axis=1)
        return (
            -(target * lp).sum() + 5 * (w * w).sum(),
            (x.T @ (np.exp(lp) - target) + 10 * w).ravel(),
        )

    sol = minimize(loss, np.zeros(x.shape[1] * 3), method="L-BFGS-B", jac=True)
    if not sol.success:
        raise ArithmeticError(sol.message)
    return softmax(logp[test] + design[test] @ sol.x.reshape(-1, 3), axis=1)


def _fold(prob, games, leagues, mu, train, test, scores):
    # Apenas placares de meses anteriores são passados a esta função.
    labels = (1 - np.sign(scores[:, 0] - scores[:, 1])).astype(int)
    p = prob[:, REF]
    pred = {name: prob[test, i] for i, name in enumerate(BASE)}

    def sparse(t, ix):
        return np.where((games[ix] < t)[:, None], prob[ix, ALT], p[ix])

    threshold = min(
        (0, 5, 10, 20),
        key=lambda t: -np.log(sparse(t, train)[np.arange(len(train)), labels]).mean(),
    )
    pred["Histórico curto"] = sparse(threshold, test)
    pred["Mando por liga"] = _calibrate(p, labels, leagues, train, test)
    platt = []
    for c in range(3):
        z = logit(p[:, c, None])
        q = LogisticRegression().fit(z[train], labels == c).predict_proba(z[test])[:, 1]
        platt.append(q)
    raw = np.column_stack(platt)
    pred["Platt"] = raw / raw.sum(1, keepdims=True)
    pred["Ensemble"] = np.einsum("nmc,m->nc", prob[test], _weights(prob[train], labels))
    features = prob[:, :, :2].reshape(len(prob), -1)
    booster = HistGradientBoostingClassifier(
        max_iter=40,
        max_leaf_nodes=5,
        min_samples_leaf=40,
        learning_rate=0.05,
        l2_regularization=2.0,
        random_state=13,
        early_stopping=False,
    )
    pred["Gradient Boosting"] = booster.fit(features[train], labels).predict_proba(
        features[test]
    )
    residual = scores - mu[train]
    shared = max(0.0, np.mean(residual[:, 0] * residual[:, 1]))
    # Um componente comum soma o mesmo número de gols aos dois lados.
    # Ele se cancela na diferença que determina o mercado 1X2.
    pred["Poisson bivariada"] = _prob(
        *(mu[test] - np.minimum(shared, 0.95 * mu[test].min(1))[:, None]).T
    )
    pooled = (100 + scores.sum(0)) / (100 + mu[train].sum(0))
    pred["Gamma global"] = _prob(*(pooled * mu[test]).T)
    corrected = mu[test].copy()
    for league in np.unique(leagues[test]):
        mask = leagues[train] == league
        other = ~mask
        prior = (100 + scores[other].sum(0)) / (100 + mu[train][other].sum(0))
        corrected[leagues[test] == league] *= (100 * prior + scores[mask].sum(0)) / (
            100 + mu[train][mask].sum(0)
        )
    pred["Gamma por liga"] = _prob(*corrected.T)
    for value in pred.values():
        if not (value > 0).all() or not np.allclose(value.sum(1), 1, rtol=1e-8):
            raise ArithmeticError("Previsão candidata inválida")
    return pred, threshold


def _metrics(name, dates, preds, y):
    months, group = np.unique(dates, return_inverse=True)
    counts = np.bincount(group)
    k = len(months)
    draws = np.random.default_rng(232).integers(k, size=(10000, k))
    sizes = counts[draws].sum(1)
    target = np.eye(3)[y]
    ix = np.arange(len(y))
    reference = -np.log(preds["Poisson"][ix, y])
    for key, p in preds.items():
        loss = -np.log(p[ix, y])
        diff = loss - reference
        blocks = np.bincount(group, weights=diff)
        lo, hi = (
            np.quantile(blocks[draws].sum(1) / sizes, [0.025, 0.975]).tolist()
            if k >= 2
            else (None, None)
        )
        hit = p.argmax(1) == y
        conf = p.max(1)
        ece = np.abs(
            np.bincount((conf * 10).astype(int), weights=hit - conf)
        ).sum() / len(y)
        yield dict(
            league=name,
            model=key,
            n=len(y),
            months=k,
            wins=int((blocks < 0).sum()),
            loss=float(loss.mean()),
            brier=float(((target - p) ** 2).sum(1).mean()),
            rps=float((np.cumsum(target - p, 1)[:, :2] ** 2).mean()),
            accuracy=float(hit.mean()),
            delta=float(diff.mean()),
            lo=lo,
            hi=hi,
            ece=float(ece),
            bias=(target - p).mean(0).tolist(),
        )


def _stamp(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("Data sem fuso")
    return instant


paired_metrics = _metrics


def _elo_fast(rows, history):
    """Davidson com K=40 e bônus de mando de 90, calculado até cada corte."""
    from collections import defaultdict
    from itertools import groupby

    output = np.empty((len(rows), 3))
    for lg in sorted({r["league"] for r in rows}):
        past = sorted(
            (r for r in history if r["league"] == lg), key=lambda r: r["date"]
        )
        order = sorted(
            (i for i, m in enumerate(rows) if m["league"] == lg),
            key=lambda i: rows[i]["trainedThrough"],
        )
        days = iter(groupby(past, key=lambda r: r["date"]))
        day, items = next(days, (None, None))
        ratings = defaultdict(float)
        offsets = []
        ties = 0

        def gap(m):
            return ratings[m["home"]] - ratings[m["away"]] + 90

        factor = np.log(10) / 800
        for cutoff, fixtures in groupby(order, key=lambda i: rows[i]["trainedThrough"]):
            while day and day <= cutoff:
                changes = defaultdict(float)
                for r in items:
                    g = gap(r)
                    z = g * factor
                    offsets.append(np.logaddexp(z, -z))
                    ties += int(r["h"] == r["a"])
                    observed = (1 + np.sign(r["h"] - r["a"])) / 2
                    d = 40 * (observed - expit(2 * z))
                    changes[r["home"]] += d
                    changes[r["away"]] -= d
                for t, d in changes.items():
                    ratings[t] += d
                day, items = next(days, (None, None))
            if not offsets:
                raise ValueError("Histórico inicial ausente para " + lg)
            x = np.array(offsets)
            coef = 0.0
            for _ in range(20):
                q = expit(coef - x)
                step = (q.sum() - ties + coef) / (1 + (q * (1 - q)).sum())
                coef -= step
                if abs(step) < 1e-10:
                    break
            for i in fixtures:
                z = gap(rows[i]) * factor
                output[i] = softmax([z, coef, -z])
    return output


def _diagnostics(result, league, ii, mu, scores, labels, forecast):
    values = mu[ii].sum(1)
    total = scores[ii].sum(1)
    p = poisson.pmf(np.arange(6), values[:, None]).mean(0)
    result["goals"].append(
        dict(
            league=league,
            n=len(ii),
            expected=float(values.mean()),
            observed=float(total.mean()),
            mae=float(np.abs(total - values).mean()),
            p=[*p.tolist(), float(poisson.sf(5, values).mean())],
            y=(np.bincount(np.minimum(total, 6), minlength=7) / len(ii)).tolist(),
        )
    )
    for key in forecast:
        classes = []
        for c in range(3):
            pred = forecast[key][ii, c]
            truth = labels[ii] == c
            bins = np.minimum((pred * 10).astype(int), 9)
            blocks = []
            for b in np.unique(bins):
                ix = bins == b
                blocks.append(
                    dict(
                        n=int(ix.sum()),
                        p=float(pred[ix].mean()),
                        y=float(truth[ix].mean()),
                    )
                )
            classes.append(blocks)
        result["reliability"].append(dict(league=league, model=key, classes=classes))


def evaluate(matches, now=None, history=None):
    """Somente previsão de partidas pré-jogo e avaliação temporal reconstituída."""
    now = now or datetime.now(UTC)
    if now.tzinfo is None:
        raise ValueError("Data sem fuso")
    today = now.astimezone(SP).date().isoformat()
    past = sorted(
        (
            m
            for m in matches
            if m["kind"] == "backtest"
            and m.get("result")
            and not m.get("stale")
            and m["date"] < today
        ),
        key=lambda m: (m["date"], m["id"]),
    )
    upcoming = [
        m
        for m in matches
        if m["kind"] == "live"
        and not m.get("result")
        and not m.get("stale")
        and m.get("recorded")
        and m.get("kickoff")
        and _stamp(m["recorded"]) <= now < _stamp(m["kickoff"])
    ]
    rows = past + upcoming
    result = dict(
        version=VERSION,
        metrics=[],
        folds=[],
        forecasts={},
        seasonMetrics=[],
        entrantMetrics=[],
        entrantDetail=dict(goals=[], reliability=[], seasonMetrics=[]),
        entrants={},
        goals=[],
        reliability=[],
    )
    if len({m["id"] for m in rows}) != len(rows):
        raise ValueError("ID duplicado na amostra paralela")
    if any(m["trainedThrough"][:7] >= m["date"][:7] for m in past):
        raise ValueError("Mês de treino incompatível com o mês do teste")
    if any(
        m["trainedThrough"] >= m["date"]
        or m["trainedThrough"] > str(_stamp(m["recorded"]).astimezone(SP).date())
        for m in upcoming
    ):
        raise ValueError("Treino posterior à previsão")
    if not past:
        return result
    prob = np.asarray([[m["models"][k] for k in BASE] for m in rows], dtype=float)
    if (
        prob.shape != (len(rows), len(BASE), 3)
        or not (prob > 0).all()
        or not np.allclose(prob.sum(2), 1, rtol=1e-8)
    ):
        raise ValueError("1X2 inválido")
    scores = np.array([tuple(map(int, m["result"].split("×"))) for m in past])
    if scores.shape != (len(past), 2) or (scores < 0).any():
        raise ValueError("Placar inválido")
    games = np.array([min(x["n"] for x in m["stats"]) for m in rows])
    if (games < 0).any():
        raise ValueError("Amostra negativa")
    dates = np.array([m["date"][:7] for m in past])
    leagues = np.array([m["league"] for m in rows])
    labels = (1 - np.sign(scores[:, 0] - scores[:, 1])).astype(int)
    extra = _elo_fast(rows, list(history)) if history is not None else None
    design = entrants(rows, history or [])
    is_entry = design.any(axis=1)
    result["entrants"] = {
        m["id"]: bool(is_entry[j]) for j, m in enumerate(rows) if j >= len(past)
    }
    mu = rates(prob[:, REF])
    forecast = {}
    keep = []
    with threadpool_limits(limits=1):
        for mo in [*np.unique(dates), None]:
            cutoff = mo if mo is not None else today[:7]
            train = np.flatnonzero(dates < cutoff)
            test = (
                np.flatnonzero(dates == mo) if mo else np.arange(len(past), len(rows))
            )
            if (
                len(train) < WARMUP
                or len(test) == 0
                or len(np.unique(labels[train])) < 3
            ):
                continue
            pred, threshold = _fold(
                prob, games, leagues, mu, train, test, scores[train]
            )
            pred["Entrada na liga"] = (
                _calibrate(prob[:, REF], labels[train], leagues, train, test, design)
                if design.shape[1]
                else prob[test, REF]
            )
            if extra is not None:
                pred["Elo 40/90"] = extra[test]
            if mo is None:
                result["forecasts"] = {
                    rows[i]["id"]: {k: v[j].tolist() for k, v in pred.items()}
                    for j, i in enumerate(test)
                }
                result.update(threshold=threshold, cutoff=cutoff)
            else:
                result["folds"].append(
                    dict(
                        month=str(mo),
                        train=len(train),
                        test=len(test),
                        threshold=threshold,
                    )
                )
                keep.extend(test)
                for name, value in pred.items():
                    forecast.setdefault(name, np.empty_like(prob[:, REF]))[test] = value
    if not keep:
        return result
    keep = np.array(keep)
    for league in ["Todas", *np.unique(leagues[keep]).tolist()]:
        ii = keep if league == "Todas" else keep[leagues[keep] == league]

        def rows_for(j):
            return _metrics(
                league, dates[j], {k: v[j] for k, v in forecast.items()}, labels[j]
            )

        result["metrics"].extend(rows_for(ii))
        _diagnostics(result, league, ii, mu, scores, labels, forecast)
        if is_entry[ii].any():
            subset = ii[is_entry[ii]]
            result["entrantMetrics"].extend(rows_for(subset))
            _diagnostics(
                result["entrantDetail"], league, subset, mu, scores, labels, forecast
            )
        if league != "Todas":
            year = np.array(
                [
                    int(d[:4])
                    - int(not league.startswith("Brasileirão") and d[5:] < "07")
                    for d in dates[ii]
                ]
            )
            for s in np.unique(year):
                entrants_this = ii[(year == s) & is_entry[ii]]
                if entrants_this.size:
                    result["entrantDetail"]["seasonMetrics"].extend(
                        dict(row, season=int(s)) for row in rows_for(entrants_this)
                    )
                result["seasonMetrics"].extend(
                    dict(row, season=int(s)) for row in rows_for(ii[year == s])
                )
    return result
