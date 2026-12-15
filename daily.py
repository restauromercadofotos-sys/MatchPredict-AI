"""Run the daily 1X2 analysis before generating the public dashboard."""

from collections import defaultdict
from datetime import datetime, UTC, timedelta
from math import log
from zoneinfo import ZoneInfo
import multiples, journal, odds_feed, challenger

SP = ZoneInfo("America/Sao_Paulo")


def confirmed(row, now):
    # Community scores can arrive during the game. Do not settle those early.
    if row["h"] is None or row["a"] is None or not row["kickoff"]:
        return False
    start = datetime.fromisoformat(row["kickoff"])
    return start + timedelta(minutes=130) <= now


def form(team, history):
    scores = []
    for r in history:
        if r["home"] == team:
            scores.append((r["h"], r["a"]))
        elif r["away"] == team:
            scores.append((r["a"], r["h"]))
    return [
        dict(
            n=len(scores[-n:]),
            points=sum(3 if a > b else int(a == b) for a, b in scores[-n:]),
            gf=sum(a for a, b in scores[-n:]),
            ga=sum(b for a, b in scores[-n:]),
        )
        for n in (5, 10, 20)
    ]


def standings(rows, season_start):
    stats = defaultdict(lambda: [0, 0, 0, 0])
    for m in rows:
        if m["date"] < season_start:
            continue
        for k, a, b in [("home", m["h"], m["a"]), ("away", m["a"], m["h"])]:
            s = stats[m[k]]
            s[0] += 3 if a > b else int(a == b)
            s[1] += a - b
            s[2] += a
            s[3] += 1
    return {
        t: dict(
            rank=1 + sum(v[:3] > s[:3] for v in stats.values()), points=s[0], games=s[3]
        )
        for t, s in stats.items()
    }


def assess(m, now):
    p = m["p"]
    m["fair"] = [1 / x for x in p]
    m["entropy"] = -sum(q * log(q) for q in p) / log(3)
    odds = m.get("odds")
    if odds:
        at = datetime.fromisoformat(m["quotedAt"])
        if (
            not (at <= now < at + timedelta(minutes=60))
            or not m.get("book")
            or m["kickoff"] <= now.isoformat()
        ):
            m.update(odds=None, market=None, book=None, quotedAt=None, movement=None)
            odds = None
    m["ev"] = [x * y - 1 for x, y in zip(p, odds)] if odds else None


def upcoming(matches, now, adaptive):
    groups = defaultdict(list)
    for m in matches:
        if (
            m["kind"] == "live"
            and not m.get("stale")
            and not m.get("result")
            and m.get("recorded")
            and datetime.fromisoformat(m["recorded"])
            <= now
            < datetime.fromisoformat(m["kickoff"])
        ):
            groups[m["date"]].append(m)
    rounds = []
    for day, items in sorted(groups.items()):
        if len(items) < 2:
            continue
        batch = multiples.analyze(items, adaptive=adaptive)
        batch.update(ids=[m["id"] for m in items], createdAt=now.isoformat())
        rounds.append(batch)
    return rounds


def optimize(result, refresh, replay=None):
    import weather

    matches = result["matches"]
    now = datetime.now(UTC)
    weather.enrich(matches, now, refresh)
    result["pricing"] = odds_feed.enrich(matches, datetime.now(UTC), refresh)
    population = (
        matches
        if replay is None
        else replay + [m for m in matches if m["kind"] == "live"]
    )
    result["challengers"] = challenger.evaluate_challengers(population)
    adaptive = journal.adaptive(population)
    now = datetime.now(UTC)
    for m in matches:
        if m["kind"] == "live":
            assess(m, now)
    rounds = upcoming(matches, now, adaptive)
    result["rounds"] = rounds
    result["lab"] = journal.process(population, rounds, datetime.now(UTC), refresh)
    print("Múltiplas", [(b["date"], b["evaluated"], b["simulations"]) for b in rounds])
