"""Isolated, read-only in-game estimates and matched retrospective benchmarks."""

import json
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.stats import skellam

from openliga import key

CACHE = Path(".cache/inplay")
URL = "https://api.openligadb.de/getmatchdata"
CODES = {"Bundesliga": "bl1", "Premier League": "pl"}
CUTS = (30, 60, 75)
BAD = (ValueError, KeyError, TypeError, IndexError, AttributeError, OverflowError)


def _stamp(value):
    stamp = datetime.fromisoformat(value)
    if not stamp.tzinfo:
        raise ValueError("Horário sem fuso")
    return stamp.astimezone(UTC)


def _valid(pair):
    return len(pair) == 2 and all(type(x) is int and x >= 0 for x in pair)


def _series(game):
    """Require ordered goals, one score increment per event and no shootouts."""
    prev, last = (0, 0), 0
    timeline = []
    for event in game["goals"]:
        minute = event["matchMinute"]
        score = event["scoreTeam1"], event["scoreTeam2"]
        if (
            type(minute) is not int or not max(1, last) <= minute <= 120
            or not _valid(score)
            or min(a-b for a, b in zip(score, prev)) < 0
            or sum(score) != sum(prev) + 1
        ):
            raise ValueError("Cronologia inválida")
        timeline.append((minute, score))
        last, prev = minute, score
    return timeline


def _split(game, kind):
    pairs = {
        (r["pointsTeam1"], r["pointsTeam2"])
        for r in game["matchResults"] if r.get("resultTypeKind") == kind
    }
    if len(pairs) != 1:
        return None
    pair = pairs.pop()
    return pair if _valid(pair) else None


def _active(game, elapsed):
    """State AT last explicit event. Never infer the current clock from kickoff."""
    if game["matchIsFinished"] is not False or not 0 <= elapsed < 130:
        return None
    if any(r.get("resultTypeKind")=="After90Minutes" for r in game["matchResults"]):
        return None
    line = _series(game)
    half = _split(game, "HalfTime")
    minute, score = line[-1] if line else (0, (0, 0))
    if half is not None and (minute <= 45 or (minute < 60 and game["goals"][-1].get("isOvertime"))):
        if line and score != half:
            return None
        minute, score = 45, half
    if not 0 < minute < 90 or minute > elapsed+1 or elapsed-minute > 24:
        return None
    return minute, score


def _load(slug, year, now, refresh, active):
    path = CACHE / f"{slug}-{year}.json"
    url = f"{URL}/{slug}/{year}"
    cached, at = [], None
    try:
        raw = json.loads(path.read_text())
        if isinstance(raw["games"],list) and _stamp(raw["at"]) <= now:
            at, cached = _stamp(raw["at"]), raw["games"]
    except (OSError, *BAD):
        pass
    ttl = timedelta(days=30) if year < now.year-int(now.month<7) else timedelta(hours=6)
    fetch = refresh and (not at or now-at >= (timedelta(minutes=5) if active else ttl))
    failed = False
    if fetch:
        try:
            with urlopen(url, timeout=12) as response:
                games = json.loads(response.read(5_000_000))
            expected = 306 if slug == "bl1" else 380
            if (not isinstance(games,list) or len(games)!=expected
                or len({g["matchID"] for g in games})!=expected
                or any(g["leagueShortcut"]!=slug or int(g["leagueSeason"])!=year for g in games)
                or sum(g["matchIsFinished"] for g in games)<sum(g["matchIsFinished"] for g in cached)):
                raise ValueError("Feed incompleto")
            CACHE.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(at=now.isoformat(), games=games)))
            tmp.replace(path)
            cached, at = games, now
        except (OSError, *BAD):
            failed = True
    return cached, dict(source=url, at=at.isoformat() if at else None, failed=failed,
                        recent=bool(refresh and not failed and at and now-at < timedelta(minutes=5)))


def _halves(history):
    from pipeline import parse
    out = {}
    for path in Path("data").glob("??.1-*.json"):
        try:
            raw = json.loads(path.read_text())
            for game in raw["matches"]:
                score = game.get("score")
                if not isinstance(score,dict) or not score.get("ht"):
                    continue
                row = parse(dict(matches=[game]), path.name[:4], path.stem[5:])[0]
                m = history.get(row["id"])
                ht = score["ht"]
                if (m and row["date"]==m["date"] and _valid(ht)
                    and tuple(score["ft"])==m["final"]
                    and all(x<=y for x,y in zip(ht,m["final"]))):
                    out[m["id"]] = tuple(ht)
        except (OSError, *BAD):
            continue
    return out


def project(rates, scores, minute):
    rates = np.array(rates,dtype=float)
    if (type(minute) is not int or not 0<=minute<90
        or rates.shape!=(len(scores),2) or not np.isfinite(rates).all()
        or np.any(rates<=0) or not all(_valid(s) for s in scores)):
        raise ValueError("Estado de jogo inválido")
    a,b = (rates*(1-minute/90)).T
    tie = np.array([v-u for u,v in scores])
    p = np.stack([skellam.sf(tie,a,b),skellam.pmf(tie,a,b),skellam.cdf(tie-1,a,b)],axis=1)
    if not np.isfinite(p).all():
        raise ValueError("Probabilidade inválida")
    p=np.clip(p,0,1)
    return p/p.sum(axis=1,keepdims=True)


def _metrics(p,y):
    target=np.eye(3)[y]
    return dict(loss=float(-np.log(np.maximum(p[np.arange(len(y)),y],1e-15)).mean()),
                brier=float(((p-target)**2).sum(axis=1).mean()),
                rps=float(((p-target).cumsum(axis=1)[:,:2]**2).mean()),
                accuracy=float((p.argmax(axis=1)==y).mean()))


def evaluate(matches, now, refresh):
    from shadow import rates
    result = dict(states=[], replay=[], sources=[], version="1.0", eligible=0)
    history, groups = {}, defaultdict(dict)
    now = _stamp(now.isoformat())
    for m in matches:
        try:
            start = _stamp(m["kickoff"])
            if m.get("stale") or m.get("trainedThrough","") >= m["date"]:
                continue
            slug = CODES.get(m["league"])
            if m["kind"]=="backtest":
                final=tuple(map(int,m["result"].split("×")))
                if not _valid(final) or start>=now or m["trainedThrough"][:7]>=m["date"][:7]:
                    continue
                history[m["id"]] = dict(m,final=final)
                if slug!="bl1":
                    continue
            elif (not slug or m["kind"]!="live" or m.get("result")
                  or not _stamp(m["recorded"])<start<=now<start+timedelta(minutes=130)):
                continue
            else:
                result["eligible"]+=1
            pair=(start.date(),key(m["home"]),key(m["away"]))
            groups[slug,start.year-int(start.month<7)][pair]=m
        except BAD:
            continue
    replay = {45:_halves(history), **{k:{} for k in CUTS}}
    for (slug,year),fixtures in groups.items():
        active=any(m["kind"]=="live" for m in fixtures.values())
        games,meta=_load(slug,year,now,refresh,active)
        result["sources"].append(meta)
        for game in games:
            try:
                start=_stamp(game["matchDateTimeUTC"])
                m=fixtures.get((start.date(),key(game["team1"]["teamName"]),key(game["team2"]["teamName"])))
                if not m:
                    continue
                if m["kind"]=="live":
                    if (not meta["recent"] or start!=_stamp(m["kickoff"])
                        or m.get("sourceID",game["matchID"])!=game["matchID"]):
                        continue
                    state=_active(game,(now-start).total_seconds()/60)
                    if not state:
                        continue
                    minute,score=state
                    intensity=rates(np.array([m["models"]["Poisson"]]))
                    result["states"].append(dict(id=m["id"],minute=minute,score=score,
                        p=project(intensity,[score],minute)[0].tolist(),at=meta["at"],source=meta["source"]))
                elif game["matchIsFinished"] is True:
                    line=_series(game)
                    final=history[m["id"]]["final"]
                    if (line[-1][1] if line else (0,0))!=final or _split(game,"After90Minutes")!=final:
                        continue
                    for minute in CUTS:
                        replay[minute][m["id"]]=next((s for t,s in reversed(line) if t<=minute),(0,0))
            except BAD:
                continue
    for minute,states in replay.items():
        if not states:
            continue
        games=[history[k] for k in states]
        y=np.array([1-int(np.sign(g["final"][0]-g["final"][1])) for g in games])
        prior=np.array([m["models"]["Poisson"] for m in games])
        posterior=project(rates(prior),list(states.values()),minute)
        result["replay"].append(dict(minute=minute,n=len(y),before=_metrics(prior,y),
                                    after=_metrics(posterior,y)))
    return result
