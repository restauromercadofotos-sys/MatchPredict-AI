"""Cotações decimais 1X2 pré-jogo, sem misturar casas ou imputar dados."""

import json
import math
import os
import re
import time
from collections import defaultdict
from datetime import UTC, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import build_opener

from context_feed import NoRedirect, stamp
from extras import club

SOURCE = "https://the-odds-api.com"
BUDGET = Path("data/odds/budget.json")
PREVIOUS = Path("public/data.json")
TTL = timedelta(hours=1)
SPORT = {
    "Premier League": "soccer_epl",
    "Bundesliga": "soccer_germany_bundesliga",
    "La Liga": "soccer_spain_la_liga",
    "Serie A": "soccer_italy_serie_a",
    "Brasileirão Série A": "soccer_brazil_campeonato",
    "Brasileirão Série B": "soccer_brazil_serie_b",
}
NAMES = {
    "bayern munchen": "bayern munich",
    "1 fc koln": "koln",
    "1 fc union berlin": "union berlin",
    "tsg 1899 hoffenheim": "hoffenheim",
    "bayer 04 leverkusen": "bayer leverkusen",
    "sv werder bremen": "werder bremen",
    "1 fsv mainz 05": "mainz 05",
    "rc celta de vigo": "celta vigo",
    "rcd espanyol de barcelona": "espanyol",
    "rcd espanyol": "espanyol",
    "real betis balompie": "real betis",
    "club atletico de madrid": "atletico madrid",
    "rayo vallecano de madrid": "rayo vallecano",
    "real sociedad de futbol": "real sociedad",
    "athletic club": "athletic bilbao",
    "atalanta bc": "atalanta",
    "genoa cfc": "genoa",
    "bologna fc 1909": "bologna",
    "as roma": "roma",
    "internazionale milano": "inter milan",
    "acf fiorentina": "fiorentina",
    "ssc napoli": "napoli",
    "ss lazio": "lazio",
    "red bull bragantino": "bragantino",
    "america mineiro": "america mg",
    "atletico goianiense": "atletico go",
    "vasco": "vasco da gama",
}


def team(name):
    k = club(name)
    return NAMES.get(k, k)


def implied(odds):
    if (
        not isinstance(odds, list)
        or len(odds) != 3
        or any(
            type(x) not in (int, float) or not math.isfinite(x) or not 1 < x <= 10000
            for x in odds
        )
    ):
        raise ValueError("Preços decimais inválidos")
    total = sum(1 / x for x in odds)
    return [1 / x / total for x in odds]


def fetch(sport, book, token):
    params = urlencode(
        dict(
            apiKey=token,
            markets="h2h",
            bookmakers=book,
            oddsFormat="decimal",
            dateFormat="iso",
        )
    )
    url = f"https://api.the-odds-api.com/v4/sports/{sport}/odds?{params}"
    with build_opener(NoRedirect).open(url, timeout=12) as response:
        data = json.loads(response.read(4_000_000))
        if not isinstance(data, list):
            raise ValueError("Resposta inválida")
        return data, int(response.headers["x-requests-remaining"])


def quotes(events, sport, book, now):
    """Índice por instante e par ordenado. Divergências no mesmo instante invalidam a cotação."""
    found = defaultdict(set)
    for event in events:
        try:
            if event["sport_key"] != sport:
                continue
            kickoff = stamp(event["commence_time"])
            home, away = event["home_team"], event["away_team"]
            if not (
                now < kickoff and team(home) and team(away) and team(home) != team(away)
            ):
                continue
            for provider in event["bookmakers"]:
                if provider["key"] != book:
                    continue
                for market in provider["markets"]:
                    if market["key"] != "h2h" or len(market["outcomes"]) != 3:
                        continue
                    at = stamp(market.get("last_update") or provider["last_update"])
                    if not now - TTL < at <= now:
                        continue
                    prices = {o["name"]: o["price"] for o in market["outcomes"]}
                    if len(prices) != 3:
                        continue
                    odds = [prices[home], prices["Draw"], prices[away]]
                    implied(odds)
                    found[kickoff, team(home), team(away)].add((at, tuple(odds)))
        except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
            continue
    out = {}
    for key, values in found.items():
        latest = max(values)[0]
        options = [list(p) for t, p in values if t == latest]
        if len(options) == 1:
            out[key] = (latest, options[0])
    return out


def read(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def enrich(matches, now, refresh):
    if not now.tzinfo:
        raise ValueError("Horário sem fuso")
    now = now.astimezone(UTC)
    token = os.getenv("THE_ODDS_API_KEY", "").strip()
    publish = os.getenv("ODDS_PUBLISH") == "yes"
    book = os.getenv("ODDS_BOOK", "").strip() or "pinnacle"
    if not re.fullmatch("[a-z0-9_]{1,40}", book):
        raise ValueError("ODDS_BOOK inválido")
    prior = {}
    if publish:
        for entry in read(PREVIOUS, {}).get("matches", []):
            if entry.get("book") != book or not entry.get("odds"):
                continue
            try:
                implied(entry["odds"])
                stamp(entry["quotedAt"])
                prior[entry["id"]] = entry
            except (TypeError, ValueError, KeyError, OverflowError):
                continue
    meta = dict(
        source=SOURCE,
        book=book,
        enabled=bool(token) and publish,
        ttlMinutes=60,
        requests=0,
        failed=[],
        covered=0,
        limited=False,
    )
    groups = defaultdict(list)
    for m in matches:
        if m.get("kind") != "live":
            continue
        m.update(
            odds=None,
            market=None,
            book=None,
            quotedAt=None,
            movement=None,
            oddsCollectedAt=None,
        )
        if not publish:
            continue
        start = stamp(m["kickoff"])
        if (
            not now < start <= now + timedelta(hours=26)
            or m.get("result")
            or m["league"] not in SPORT
        ):
            continue
        groups[SPORT[m["league"]]].append(m)

    day = now.date().isoformat()
    state = read(BUDGET, {})
    if state.get("day") != day:
        state = dict(day=day, calls=0, last={})
    available = 16 - state["calls"]
    for sport, fixtures in sorted(
        groups.items(), key=lambda p: min(m["kickoff"] for m in p[1])
    ):
        index = {}
        last = state["last"].get(sport)
        if (
            refresh
            and token
            and publish
            and (not last or now - stamp(last) >= timedelta(minutes=30))
        ):
            if available <= 0:
                meta["limited"] = True
            else:
                if meta["requests"]:
                    time.sleep(0.35)
                meta["requests"] += 1
                state["calls"] += 1
                state["last"][sport] = now.isoformat()
                available -= 1
                try:
                    rows, remaining = fetch(sport, book, token)
                    available = min(available, remaining)
                    index = quotes(rows, sport, book, now)
                except (OSError, TypeError, KeyError, ValueError, OverflowError):
                    # Não registrar exceções HTTP que podem conter a URL com chave.
                    meta["failed"].append(sport)
        for m in fixtures:
            old = prior.get(m["id"])
            if old and any(
                old.get(k) != m[k] for k in ("home", "away", "league", "kickoff")
            ):
                old = None
            key = (stamp(m["kickoff"]), team(m["home"]), team(m["away"]))
            quote = index.get(key)
            movement = None
            collected = now.isoformat()
            if old:
                last_at = stamp(old["quotedAt"])
                if last_at > now:
                    continue
                if quote and quote[0] > last_at:
                    movement = [
                        round(new - prev, 6) for new, prev in zip(quote[1], old["odds"])
                    ]
                elif now - last_at < TTL:
                    if quote and quote[0] == last_at and quote[1] != old["odds"]:
                        continue
                    quote = (last_at, old["odds"])
                    movement = old.get("movement")
                    collected = old.get("oddsCollectedAt")
            if quote:
                at, odds = quote
                m.update(
                    odds=odds,
                    market=implied(odds),
                    book=book,
                    quotedAt=at.isoformat(),
                    movement=movement,
                    oddsCollectedAt=collected,
                )
                meta["covered"] += 1
    if meta["requests"]:
        BUDGET.parent.mkdir(exist_ok=True, parents=True)
        tmp = BUDGET.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, sort_keys=True))
        tmp.replace(BUDGET)
    return meta
