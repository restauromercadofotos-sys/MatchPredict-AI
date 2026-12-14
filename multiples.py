"""Pesquisa de múltiplas 1X2. Ver ENGINE.md para as hipóteses e os limites."""

from collections import Counter
from typing import NamedTuple
from heapq import nlargest
from math import comb, isfinite, log, prod, sqrt

import numpy as np

EXACT_LIMIT = 65536
MAX_LEGS = 20


def _check(p):
    if (
        len(p) != 3
        or any(not isfinite(x) or not 0 < x < 1 for x in p)
        or abs(sum(p) - 1) > 1e-8
    ):
        raise ValueError("Distribuição 1X2 inválida")


def wilson(hits, n):
    """Intervalo binomial de 95% para o erro de integração Monte Carlo."""
    z = 1.95996398454
    p = hits / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    r = z * sqrt((p * (1 - p) + z * z / (4 * n)) / n) / d
    return [max(0.0, m - r) if hits else 0.0, min(1.0, m + r) if hits < n else 1.0]


def _simulate(probabilities, keys, seed):
    """Cada escolha é (índice do jogo, índice 1X2). Os jogos são sorteados uma única vez."""
    if not keys:
        return 0, {}
    # Aproximar pelo menos 100 sucessos esperados por múltipla, em blocos de 100 mil.
    rarest = min(prod(probabilities[i][j] for i, j in key) for key in keys)
    n = 100000 * min(10, max(1, int(np.ceil(0.001 / max(rarest, 0.0001)))))
    rng = np.random.default_rng(seed)
    counts = Counter()
    for _ in range(n // 100000):
        masks = {}
        for i, (a, b, _) in enumerate(probabilities):
            u = rng.random(100000)
            left, right = u < a, u >= a + b
            for j, outcome in enumerate((left, ~(left | right), right)):
                masks[i, j] = int.from_bytes(np.packbits(outcome), "little")
        for key in keys:
            hit = masks[key[0]]
            for leg in key[1:]:
                hit &= masks[leg]
                if not hit:
                    break
            counts[key] += hit.bit_count()
    return n, counts


def correlation(first, second, probabilities):
    """Correlação exata entre indicadores de acerto sob independência dos jogos."""
    a = prod(probabilities[i][j] for i, j in first)
    b = prod(probabilities[i][j] for i, j in second)
    union = set(first).union(second)
    if len(union) == len(first) + len(second) and len(dict(union)) == len(union):
        return 0.0
    joint = (
        prod(probabilities[i][j] for i, j in union)
        if len(dict(union)) == len(union)
        else 0.0
    )
    return min(1.0, max(-1.0, (joint - a * b) / sqrt(a * (1 - a) * b * (1 - b))))


class Node(NamedTuple):
    key: tuple = ()
    p: float = 1.0
    floor: float = 1.0
    odd: float = 1.0
    draw: bool = False
    favorite: bool = True
    deep: bool = True
    edge: bool = True
    leagues: int = 0
    teams: int = 0


def _groups(pool, width, priced, final):
    # Poda separada por objetivo. Não excluir prefixos de EV negativo:
    # uma escolha futura ainda pode tornar o produto maior que 1.
    def top(nodes, score):
        return nlargest(width, nodes, key=score)

    yield "A", top(pool, lambda x: x.p)
    yield "D", top((x for x in pool if x.favorite), lambda x: x.p)
    yield "E", top((x for x in pool if x.draw), lambda x: x.p)
    yield "G", top(pool, lambda x: (x.leagues.bit_count(), x.p))
    yield "H", top((x for x in pool if x.deep), lambda x: x.floor)
    if priced:
        yield "B", top(
            (x for x in pool if x.odd and (not final or x.p * x.odd > 1)),
            lambda x: x.p * x.odd,
        )
        yield "C", top(
            (x for x in pool if x.odd and (not final or x.floor * x.odd > 1)),
            lambda x: (x.floor, x.p * x.odd),
        )
        yield "F", top(
            (x for x in pool if x.edge and (not final or x.p * x.odd > 1)),
            lambda x: x.p * x.odd,
        )


def _prepare(matches):
    items = {}
    for m in matches:
        if m.get("stale"):
            continue
        uid = m["id"]
        if not uid:
            raise ValueError("ID vazio")
        if uid in items and items[uid] != m:
            raise ValueError("Dados conflitantes")
        items[uid] = m
    rows = sorted(items.values(), key=lambda x: x["id"])
    if len({m.get("date") for m in rows}) > 1:
        raise ValueError("Datas diferentes")
    if len({m.get("book") for m in rows if m.get("odds") is not None}) > 1:
        raise ValueError("Cotações de provedores diferentes")
    teams = {}
    leagues = {}
    odds = []
    priced = False
    for i, m in enumerate(rows):
        p = m["p"]
        _check(p)
        ps = [p] + [a for k, a in m.get("models", {}).items() if k != "Frequência"]
        for a in ps:
            _check(a)
        home = m.get("home", f"{i}/M").strip().casefold()
        away = m.get("away", f"{i}/V").strip().casefold()
        if not home or not away or home == away:
            raise ValueError("Clube inválido")
        bits = (1 << teams.setdefault(home, len(teams))) | (
            1 << teams.setdefault(away, len(teams))
        )
        league = 1 << leagues.setdefault(m.get("league"), len(leagues))
        stats = m.get("stats") or []
        deep = len(stats) == 2 and all(s.get("n", 0) >= 20 for s in stats)
        prices = m.get("odds")
        if prices is not None:
            if len(prices) != 3 or not all(
                isfinite(x) and 1 < x <= 1e6 for x in prices
            ):
                raise ValueError("Cotação inválida")
            priced = True
            margin = sum(1 / x for x in prices)
        options = []
        for j, q in enumerate(p):
            odd = prices[j] if prices is not None else 0.0
            options.append(
                Node(
                    ((i, j),),
                    q,
                    min(a[j] for a in ps),
                    odd,
                    j == 1,
                    q == max(p),
                    deep,
                    bool(odd and q * odd * margin > 1.0),
                    league,
                    bits,
                )
            )
        odds.append(options)
    return rows, odds, priced


def _search(choices, priced, width, exact):
    layers = [[Node()]] + [[] for _ in range(min(MAX_LEGS, len(choices)))]
    evaluated = 0
    for i, options in enumerate(choices):
        for size in range(min(i + 1, MAX_LEGS), 0, -1):
            layer = layers[size]
            before = len(layer)
            for a in layers[size - 1]:
                if a.teams & options[0].teams:
                    continue
                for b in options:
                    layer.append(
                        Node(
                            a.key + b.key,
                            a.p * b.p,
                            a.floor * b.floor,
                            a.odd * b.odd,
                            a.draw or b.draw,
                            a.favorite and b.favorite,
                            a.deep and b.deep,
                            a.edge and b.edge,
                            a.leagues | b.leagues,
                            a.teams | b.teams,
                        )
                    )
            if size >= 2:
                evaluated += len(layer) - before
            if not exact and len(layer) > width * 3:
                layers[size] = list(
                    dict.fromkeys(
                        node
                        for _, group in _groups(layer, width, priced, False)
                        for node in group
                    )
                )
    return layers[2:], evaluated


def analyze(matches, adaptive=None, simulate=True):
    """Analisar apenas uma data. O chamador recorta o horário e valida cotações."""
    rows, choices, priced = _prepare(matches)
    n = len(rows)
    possible = sum(comb(n, k) * 3**k for k in range(2, min(n, MAX_LEGS) + 1))
    exact = possible <= EXACT_LIMIT
    width = 9
    layers, evaluated = _search(choices, priced, width, exact)
    winners = {}
    for layer in layers:
        for code, group in _groups(layer, width, priced, True):
            winners.setdefault(code, []).extend(group)
    scores = {
        "A": lambda x: x.p,
        "B": lambda x: x.p * x.odd,
        "C": lambda x: (x.floor, x.p * x.odd),
        "D": lambda x: x.p,
        "E": lambda x: x.p,
        "F": lambda x: x.p * x.odd,
        "G": lambda x: (x.leagues.bit_count() / len(x.key), x.p),
        "H": lambda x: x.floor,
    }
    ranks = {}
    for code, nodes in winners.items():
        for rank, node in enumerate(sorted(nodes, key=scores[code], reverse=True), 1):
            r = ranks.setdefault(node, {})
            r[code] = rank
            if code == adaptive:
                r["I"] = rank
    ps = [m["p"] for m in rows]
    seed = 20261214
    sims, hits = _simulate(ps, [x.key for x in ranks], seed) if simulate else (0, {})
    appearances = Counter(leg for x in ranks for leg in x.key)
    ranking = []
    for x, codes in sorted(ranks.items(), key=lambda it: -it[0].p):
        legs = []
        for i, j in x.key:
            removed = x.p / ps[i][j]
            legs.append(
                dict(
                    id=rows[i]["id"],
                    outcome=j,
                    withoutP=removed,
                    withoutEV=(
                        removed * x.odd / choices[i][j].odd - 1 if x.odd else None
                    ),
                )
            )
        ranking.append(
            dict(
                legs=legs,
                strategies=list(codes),
                ranks=codes,
                p=x.p,
                risk=1 - x.p,
                fair=1 / x.p,
                odd=x.odd or None,
                ev=x.p * x.odd - 1 if x.odd else None,
                stress=x.floor,
                uncertainty=-sum(q * log(q) for i, _ in x.key for q in ps[i])
                / (len(x.key) * log(3)),
                mc=hits[x.key] / sims if sims else None,
                interval=wilson(hits[x.key], sims) if sims else None,
                correlation=correlation(x.key, winners["A"][0].key, ps),
                concentration=max(appearances[k] for k in x.key) / len(ranks),
            )
        )
    return dict(
        date=rows[0].get("date") if n else None,
        possible=str(possible),
        evaluated=evaluated,
        method="exact" if exact else "beam",
        simulations=sims,
        ranking=ranking,
        seed=seed,
        eligible=n,
        adaptive=adaptive,
    )
