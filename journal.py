"""Diário encadeado de múltiplas e comparação retrospectiva sem cotações fabricadas."""

from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from math import isfinite, prod, log
import json
import re

LOG = Path("data/journal")
FIELDS = (
    "date",
    "home",
    "away",
    "league",
    "kickoff",
    "p",
    "models",
    "version",
    "recorded",
    "odds",
    "market",
    "book",
    "quotedAt",
)
GENESIS = "0" * 64


def canonical(item):
    return json.dumps(
        item, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    )


def digest(item):
    return sha256(canonical(item).encode()).hexdigest()


def read_log(path):
    entries = []
    prev = GENESIS
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                item = json.loads(line)
                signature = item.pop("hash")
                if item["prev"] != prev or digest(item) != signature:
                    raise ValueError("Cadeia de múltiplas inválida")
                prev = signature
                entries.append(item["payload"])
    return entries, prev


def append(path, entries, prev):
    if not entries:
        return
    lines = []
    for payload in entries:
        item = dict(prev=prev, payload=payload)
        prev = digest(item)
        lines.append(canonical(dict(item, hash=prev)) + "\n")
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("a", encoding="utf-8") as f:
        f.writelines(lines)


def outcome(score):
    m = re.fullmatch(r"\s*(\d+)\s*[×x:-]\s*(\d+)\s*", score or "")
    if not m:
        return None
    a, b = map(int, m.groups())
    return 0 if a > b else 1 if a == b else 2


def instant(value):
    t = datetime.fromisoformat(value)
    if not t.tzinfo:
        raise ValueError("Horário sem fuso")
    return t.astimezone(timezone.utc)


def metrics(rows):
    n = len(rows)
    if not n:
        return None
    bins = defaultdict(list)
    brier = loss = hits = priced = 0
    cash = peak = drawdown = 0.0
    by_day = defaultdict(float)
    for row in rows:
        y = int(row["hit"])
        p = row["p"]
        if not 0 < p < 1:
            raise ValueError("Probabilidade conjunta inválida")
        hits += y
        brier += (p - y) ** 2
        loss -= log(max(1e-300, p if y else 1 - p))
        bins[int(p * 10)].append((p, y))
        if row.get("odd") is not None:
            odd = row["odd"]
            if not isfinite(odd) or odd <= 1:
                raise ValueError("Odd decimal inválida")
            priced += 1
            by_day[row["date"]] += odd * y - 1
    for day in sorted(by_day):
        cash += by_day[day]
        peak = max(peak, cash)
        drawdown = max(drawdown, peak - cash)
    points = [
        dict(
            n=len(values),
            p=sum(p for p, _ in values) / len(values),
            y=sum(y for _, y in values) / len(values),
        )
        for _, values in sorted(bins.items())
    ]
    return dict(
        n=n,
        hits=hits,
        accuracy=hits / n,
        brier=brier / n,
        loss=loss / n,
        priced=priced,
        roi=cash / priced if priced else None,
        drawdown=drawdown if priced else None,
        bins=points,
    )


def group(rows, field):
    index = defaultdict(list)
    for row in rows:
        index[row[field]].append(row)
    return [dict(key=x, **metrics(g)) for x, g in sorted(index.items())]


def summarize(rows):
    # A mesma múltipla pode ser a primeira escolha de várias estratégias.
    unique = list({r["key"]: r for r in rows}.values())
    groups = {k: group(unique, k) for k in ("size", "league", "band", "date")}
    for item in groups["date"]:
        item.pop("bins")
    benchmark = defaultdict(list)
    for r in unique:
        for name, p in r["models"].items():
            benchmark[name].append(dict(p=p, hit=r["hit"]))
    return dict(
        summary=metrics(unique),
        strategy=group(rows, "strategy"),
        models=[dict(key=name, **metrics(g)) for name, g in sorted(benchmark.items())],
        **groups
    )


def adaptive_choice(past):
    """Exigir dois blocos consecutivos de 40 dias comparáveis contra A."""
    base = past.get("A", {})
    if len(base) < 80:
        return None
    days = sorted(base)[-80:]
    scores = []
    for name, series in past.items():
        if name in ("A", "I") or not all(d in series for d in days):
            continue
        diff = [series[d] - base[d] for d in days]
        if sum(diff[:40]) > 0 and sum(diff[40:]) > 0:
            scores.append((sum(diff), name))
    return max(scores)[1] if scores else None


def first_cards(cards):
    candidates = {}
    for index, c in enumerate(cards):
        for s in c["strategies"]:
            key = (s, len(c["legs"]))
            rank = c.get("ranks", {}).get(s, index + 1)
            if key not in candidates or rank < candidates[key][0]:
                candidates[key] = (rank, c)
    return {key: item[1] for key, item in candidates.items()}


def selections(c):
    legs = sorted((x["id"], x["outcome"]) for x in c["legs"])
    if (
        not 2 <= len(legs) <= 20
        or len(dict(legs)) != len(legs)
        or any(i not in (0, 1, 2) for _, i in legs)
    ):
        raise ValueError("Múltipla inválida")
    return legs


def evaluate(c, games, strategy, results):
    legs = selections(c)
    models = set.intersection(*(set(games[k]["models"]) for k, _ in legs))
    predicted = {
        name: prod(games[k]["models"][name][i] for k, i in legs) for name in models
    }
    odd = c.get("odd")
    if odd and all(games[k].get("market") for k, _ in legs):
        predicted["Mercado sem margem"] = prod(games[k]["market"][i] for k, i in legs)
    band = (
        "Sem cotação"
        if odd is None
        else (
            "1–<2" if odd < 2 else "2–<5" if odd < 5 else "5–<10" if odd < 10 else "10+"
        )
    )
    leagues = {games[k]["league"] for k, _ in legs}
    return dict(
        strategy=strategy,
        size=len(legs),
        date=games[legs[0][0]]["date"],
        odd=odd,
        p=c["p"],
        hit=all(outcome(results[k]) == i for k, i in legs),
        models=predicted,
        league=next(iter(leagues)) if len(leagues) == 1 else "Várias ligas",
        band=band,
        key=tuple(legs),
    )


_history_cache = {}


def _history(matches):
    from multiples import analyze

    historical = [
        m
        for m in matches
        if m["kind"] == "backtest"
        and not m.get("stale")
        and outcome(m.get("result")) is not None
        and m["trainedThrough"] < m["date"]
    ]
    key = digest(historical)
    if key in _history_cache:
        return _history_cache[key]
    days = defaultdict(list)
    for m in historical:
        days[m["date"]].append(m)
    past = defaultdict(dict)
    rows = []
    for day, batch in sorted(days.items()):
        if len(batch) < 2:
            continue
        games = {m["id"]: dict(m, result=None, odds=None, market=None) for m in batch}
        choice = adaptive_choice(past)
        ranking = analyze(list(games.values()), adaptive=choice, simulate=False)[
            "ranking"
        ]
        results = {m["id"]: m["result"] for m in batch}
        for (strategy, size), c in first_cards(ranking).items():
            r = evaluate(c, games, strategy, results)
            rows.append(r)
            if size == 2:
                past[strategy][day] = int(r["hit"])
    value = (summarize(rows), adaptive_choice(past), rows)
    _history_cache.clear()
    _history_cache[key] = value
    return value


def _backtest(matches):
    return _history(matches)[:2]


def retrospective_rows(matches):
    """Read-only view of the first card per day, strategy and size."""
    return _history(matches)[2]


def settled_rows(path=None):
    """Read settled leader cards without updating journals."""
    rows = []
    for file in sorted((path or LOG).glob("*.jsonl")):
        rows.extend(_day({}, [], None, False, file)[0])
    return rows


def adaptive(matches):
    return _backtest(matches)[1]


def capture(c, matches, now, date):
    legs = selections(c)
    games = {}
    for k, i in legs:
        g = matches[k]
        if (
            g["date"] != date
            or g["kind"] != "live"
            or g.get("result")
            or g.get("stale")
            or not g.get("recorded")
            or not instant(g["recorded"]) <= now < instant(g["kickoff"])
        ):
            return None
        games[k] = {field: g.get(field) for field in FIELDS}
    p = prod(games[k]["p"][i] for k, i in legs)
    if abs(c["p"] - p) > max(1e-20, p * 1e-7):
        raise ValueError("Probabilidade inconsistente")
    odd = c.get("odd")
    if odd is not None:
        if len({g["book"] for g in games.values()}) != 1 or not all(
            g["book"] and g["odds"] and g["quotedAt"] and instant(g["quotedAt"]) <= now
            for g in games.values()
        ):
            raise ValueError("Cotação sem procedência")
        if abs(prod(games[k]["odds"][i] for k, i in legs) - odd) > odd * 1e-7:
            raise ValueError("Odd inconsistente")
    payload = dict(
        type="forecast",
        date=date,
        legs=[dict(id=k, outcome=i) for k, i in legs],
        games=[digest(games[k]) for k, i in legs],
        strategies=c["strategies"],
        p=p,
        odd=odd,
        engine="2.0",
    )
    return dict(payload, id=digest(payload), at=now.isoformat())


def _day(lookup, rounds, now, refresh, path):
    entries, prev = read_log(path)
    references = {e["id"]: e["values"] for e in entries if e["type"] == "game"}
    records = {e["id"]: e for e in entries if e["type"] == "forecast"}
    settlements = {e["id"]: e for e in entries if e["type"] == "settled"}

    def resolve(c):
        return {
            leg["id"]: references[ref]
            for leg, ref in zip(c["legs"], c["games"], strict=True)
        }

    new = []
    if refresh:
        if isinstance(rounds, dict):
            rounds = [rounds] if "ranking" in rounds else list(rounds.values())
        for batch in rounds:
            leaders = first_cards(batch["ranking"])
            for card in batch["ranking"]:
                item = capture(card, lookup, now, batch["date"])
                if not item or item["id"] in records:
                    continue
                for ref, leg in zip(item["games"], item["legs"]):
                    if ref in references:
                        continue
                    g = lookup[leg["id"]]
                    fields = {field: g.get(field) for field in FIELDS}
                    references[ref] = fields
                    new.append(dict(type="game", id=ref, values=fields))
                item["first"] = [
                    s
                    for s in card["strategies"]
                    if leaders[s, len(card["legs"])] is card
                ]
                new.append(item)
                records[item["id"]] = item
        for uid, c in records.items():
            if uid in settlements:
                continue
            if not all(
                k in lookup
                and lookup[k]["kickoff"] == m["kickoff"]
                and instant(m["kickoff"]) < now
                and outcome(lookup[k].get("result")) is not None
                for k, m in resolve(c).items()
            ):
                continue
            scores = {k: lookup[k]["result"] for k in resolve(c)}
            hit = all(outcome(scores[k]) == i for k, i in selections(c))
            entry = dict(
                type="settled",
                id=uid,
                at=now.isoformat(),
                hit=hit,
                results=scores,
                profit=(c["odd"] * hit - 1) if c["odd"] else None,
            )
            settlements[uid] = entry
            new.append(entry)
    rows = []
    seen = set()
    for uid, c in records.items():
        for s in c["first"]:
            key = (c["date"], s, len(c["legs"]))
            if key in seen:
                continue
            seen.add(key)
            if uid in settlements:
                rows.append(evaluate(c, resolve(c), s, settlements[uid]["results"]))

    if refresh:
        append(path, new, prev)
    return rows, len(records), len(settlements)


def process(matches, rounds, now, refresh, path=None):
    path = path or LOG
    historical, choice = _backtest(matches)
    lookup = {m["id"]: m for m in matches}
    if isinstance(rounds, dict):
        rounds = [rounds] if "ranking" in rounds else list(rounds.values())
    by_day = defaultdict(list)
    for batch in rounds:
        if batch.get("ranking"):
            day = batch["date"]
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                raise ValueError("Data inválida")
            by_day[day].append(batch)
    rows = []
    recorded = settled = 0
    for day in sorted(set(by_day) | {p.stem for p in path.glob("*.jsonl")}):
        batch, n, k = _day(lookup, by_day[day], now, refresh, path / (day + ".jsonl"))
        rows.extend(batch)
        recorded += n
        settled += k
    return dict(
        backtest=historical,
        live=summarize(rows),
        adaptive=choice,
        recorded=recorded,
        settled=settled,
    )
