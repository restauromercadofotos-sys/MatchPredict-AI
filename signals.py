"""Prospective single-factor comparisons. No historical or synthetic backfill."""

from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
import json
import math
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax

from context_feed import NoRedirect, stamp, valid_url
from odds_feed import implied

LOG = Path("data/signals/observations-v1.jsonl")
WARMUP = 100
HOUR = timedelta(hours=1)
# All optional provider fields are numeric summaries. Never archive its URL or payload.
BOUNDS = {
    "xg": [15] * 4,
    "injuries": [50] * 2,
    "suspensions": [50] * 2,
    "rotation": [11] * 2,
    "ppda": [200] * 2,
    "travelKm": [30000] * 2,
    "load14": [14] * 2,
    "coachGames": [3000] * 2,
    "neutral": [1],
    "restDays": [365] * 2,
    "shotsInBox": [100] * 2,
}
COUNTS = {"injuries", "suspensions", "rotation", "load14", "coachGames", "neutral"}


def vector(values, maxima, integer=False):
    return (
        isinstance(values, list)
        and len(values) == len(maxima)
        and all(
            type(v) in ((int,) if integer else (int, float)) and 0 <= v <= limit
            for v, limit in zip(values, maxima)
        )
    )


def optional_feed(refresh):
    url = os.environ.get("SIGNALS_URL")
    if not url or os.environ.get("SIGNALS_PUBLISH") != "yes":
        return {}, "disabled"
    if not refresh:
        return {}, "offline"
    try:
        parsed = urlsplit(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
        ):
            raise ValueError
        with build_opener(NoRedirect).open(Request(url), timeout=10) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError
        rows = json.loads(data)
        if not isinstance(rows, list) or len(rows) > 1000:
            raise ValueError
        result = {}
        for row in rows:
            key = (row["id"], stamp(row["kickoff"]))
            result[key] = None if key in result else row
        return result, "ok"
    except Exception:
        # urllib and decoder errors may contain the request URL or a credential.
        return {}, "failed"


def licensed(row, m, now):
    if not row:
        return {}
    try:
        at = stamp(row["publishedAt"])
        if (
            not all(row[k] == m[k] for k in ("home", "away", "league"))
            or not valid_url(row["source"])
            or row["source"] == os.environ.get("SIGNALS_URL")
            or not timedelta() <= now - at <= 24 * HOUR
            or stamp(row["through"]) > at
        ):
            return {}
        out = {}
        for name, maxima in BOUNDS.items():
            values = row.get(name)
            if not vector(values, maxima, name in COUNTS):
                continue
            if name == "xg" and not (
                vector(row.get("sample"), [10, 10], True) and min(row["sample"]) >= 5
            ):
                continue
            out[name] = dict(
                values=values,
                source=row["source"],
                at=at.isoformat(),
                through=stamp(row["through"]).isoformat(),
            )
            if name == "xg":
                out[name]["sample"] = row["sample"]
        return out
    except (TypeError, ValueError, KeyError, OverflowError, AttributeError):
        return {}


def snapshot(m, details, provider, now):
    signals = licensed(provider, m, now)

    def recent(s, max_age):
        try:
            return timedelta() <= now - stamp(s) <= max_age
        except (TypeError, ValueError, OverflowError):
            return False

    w = m.get("weather")
    if w and recent(w.get("collectedAt"), 3 * HOUR):
        v = [w.get(k) for k in ("temp", "rain", "wind")]
        expected = (stamp(m["kickoff"]) + HOUR / 2).replace(
            minute=0, second=0, microsecond=0
        )
        if (
            w.get("hour") == expected.isoformat()
            and type(v[0]) in (int, float)
            and -90 <= v[0] <= 65
            and vector(v[1:], [100, 450])
        ):
            signals["weather"] = dict(
                values=v, source="Open-Meteo", at=w["collectedAt"], hour=w["hour"]
            )
    if (
        m.get("odds")
        and m.get("book")
        and recent(m.get("quotedAt"), HOUR)
        and recent(m.get("oddsCollectedAt"), HOUR)
    ):
        try:
            if stamp(m["quotedAt"]) <= stamp(m["oddsCollectedAt"]):
                signals["market"] = dict(
                    values=implied(m["odds"]),
                    at=m["quotedAt"],
                    collectedAt=m["oddsCollectedAt"],
                    source="The Odds API",
                    book=m["book"],
                )
        except ValueError:
            pass
    signals["history"] = dict(
        values=[s["n"] for s in m["stats"]], source="ledger", at=m["recorded"]
    )
    rest = [s.get("rest") for s in m["stats"]]
    if vector(rest, [365, 365], True):
        signals["leagueRest"] = dict(values=rest, source="ledger", at=m["recorded"])
    # A partial injury list does not establish how many players are available.
    # Only confirmed fixture-specific information is archived, without names.
    events = {}
    for side in ("home", "away"):
        for note in details.get(m[side], []):
            try:
                kind = note["type"]
                if (
                    note.get("stale")
                    or note["team"] != m[side]
                    or kind
                    not in ("Escalação", "Desfalque", "Suspensão", "Lesão", "Retorno")
                    or note["status"] != "Confirmado"
                    or not valid_url(note["source"])
                    or not recent(note["collectedAt"], 24 * HOUR)
                    or stamp(note["date"]) > stamp(note["collectedAt"])
                ):
                    continue
                key = side, kind, note.get("player")
                events[key] = dict(
                    side=side, kind=kind, at=note["collectedAt"], source=note["source"]
                )
            except (KeyError, TypeError, ValueError, OverflowError):
                continue
    if events:
        signals["context"] = dict(events=list(events.values()))
    return signals


def _correction(train):
    """Regularized correction of log Poisson odds, one group at a time."""
    if len(train) < WARMUP or len({y for _, _, y in train}) < 3:
        return None
    X = np.array([x for x, _, _ in train], float)
    offset = np.log([prior for _, prior, _ in train])
    Y = np.eye(3)[[y for _, _, y in train]]
    mu = X.mean(0)
    sd = X.std(0)
    if not np.any(sd > 1e-8):
        return None
    sd = np.where(sd > 1e-8, sd, np.inf)
    X = (X - mu) / sd

    def objective(w):
        lp = log_softmax(offset + X @ w.reshape(-1, 3), axis=1)
        return -(Y * lp).sum() + 5 * (w @ w), (X.T @ (np.exp(lp) - Y)).ravel() + 10 * w

    model = minimize(objective, np.zeros(3 * X.shape[1]), jac=True, method="L-BFGS-B")
    if not model.success:
        return None
    return mu, sd, model.x.reshape(-1, 3)


def candidate(train, values, p, cache=None, key=None):
    if cache is None:
        cache = {}
    if key not in cache:
        cache[key] = _correction(train)
    if cache[key] is None:
        return None
    mu, sd, coef = cache[key]
    q = softmax(np.log(p) + ((np.array(values) - mu) / sd) @ coef)
    if np.all(q > 0) and np.all(np.isfinite(q)):
        return q.tolist()


def metrics(name, phase, rows):
    def score(index):
        p = np.asarray([r[index] for r in rows])
        y = np.asarray([r[2] for r in rows])
        error = p - np.eye(3)[y]
        return dict(
            loss=float(-np.log(p[np.arange(len(y)), y]).mean()),
            brier=float((error**2).sum(1).mean()),
            rps=float((error.cumsum(1)[:, :2] ** 2).mean()),
            accuracy=float((p.argmax(1) == y).mean()),
        )

    baseline = score(1)
    q = score(0)
    return dict(
        signal=name,
        horizon=phase,
        n=len(rows),
        **q,
        baseline=baseline,
        baselineLoss=baseline["loss"],
        delta=q["loss"] - baseline["loss"],
    )


def coach_tenure(m, profiles, now):
    # Dias desde a nomeação divulgada. Não presumir a data para um técnico sem registro.
    try:
        rows = [profiles[m[side]] for side in ("home", "away")]
        if any(
            r["stale"]
            or not timedelta() <= now - stamp(r["at"]) < 24 * HOUR
            or not r["coach"]
            or not valid_url(r["url"])
            for r in rows
        ):
            return None
        if rows[0]["url"] != rows[1]["url"] or rows[0]["at"] != rows[1]["at"]:
            return None
        values = [
            (now.date() - datetime.strptime(r["appointed"], "%Y-%m-%d").date()).days
            for r in rows
        ]
        if vector(values, [3650, 3650], True):
            return dict(values=values, at=rows[0]["at"], source=rows[0]["url"])
    except (KeyError, ValueError, TypeError, OverflowError):
        return None


def evaluate(result, now, refresh):
    if not now.tzinfo:
        raise ValueError("Horário sem fuso")
    now = now.astimezone(UTC)
    live = {m["id"]: m for m in result["matches"] if m["kind"] == "live"}
    future = [
        m
        for m in live.values()
        if not m.get("result")
        and not m.get("stale")
        and m.get("recorded")
        and stamp(m["recorded"]) <= now < stamp(m["kickoff"])
    ]
    feed, status = optional_feed(refresh and bool(future))
    if feed:
        now = max(now, datetime.now(UTC))
        future = [m for m in future if now < stamp(m["kickoff"])]
    entries = (
        [json.loads(line) for line in LOG.read_text().splitlines()]
        if LOG.exists()
        else []
    )
    outcomes = {(e["id"], e["kickoff"]): e for e in entries if "score" in e}
    obs = [e for e in entries if "signals" in e]
    additions = []
    conflicts = set()
    for uid, kickoff in sorted({(e["id"], e["kickoff"]) for e in obs}):
        m = live.get(uid)
        if (
            not m
            or kickoff != m["kickoff"]
            or stamp(kickoff) + timedelta(minutes=130) > now
        ):
            continue
        score = m.get("result")
        if not score or not re.fullmatch(r"\d+\s*×\s*\d+", score):
            continue
        a, b = map(int, score.split("×"))
        old = outcomes.get((uid, kickoff))
        if old and [a, b] != old["score"]:
            conflicts.add((uid, kickoff))
        elif not old and refresh:
            additions.append(
                dict(id=uid, kickoff=kickoff, score=[a, b], at=now.isoformat())
            )
    train = defaultdict(list)
    evaluated = defaultdict(list)
    seen = set()
    settled = set()
    for e in obs:
        key = e["id"], e["kickoff"]
        label = outcomes.get(key)
        for name, signal in e["signals"].items():
            slot = key, e["phase"], name
            if slot in seen:
                raise ValueError("Sinal pré-jogo duplicado")
            seen.add(slot)
            if not label or key in conflicts or not live.get(key[0], {}).get("result"):
                continue
            if live[key[0]]["kickoff"] != key[1] or not (
                stamp(e["at"]) < stamp(key[1]) < stamp(label["at"]) < now
            ):
                continue
            settled.add(key)
            a, b = label["score"]
            y = 0 if a > b else 2 if a < b else 1
            group = name, e["phase"]
            if name not in ("context", "lineups", "market"):
                train[group].append((signal["values"], e["p"], y))
            if name in e["forecast"]:
                evaluated[group].append((e["forecast"][name], e["p"], y))
    coverage = Counter(
        dict.fromkeys(
            [
                *BOUNDS,
                "market",
                "weather",
                "lineups",
                "context",
                "leagueRest",
                "coachTenure",
                "history",
            ],
            0,
        )
    )
    models = {}
    for m in future:
        start = stamp(m["kickoff"])
        remaining = start - now
        phase = (
            ">24h" if remaining > 24 * HOUR else "1–24h" if remaining >= HOUR else "<1h"
        )
        signals = snapshot(
            m,
            result.get("details", {}).get(m["id"], {}),
            feed.get((m["id"], start)),
            now,
        )
        tenure = coach_tenure(m, result.get("web", {}).get("profiles", {}), now)
        if tenure:
            signals["coachTenure"] = tenure
        coverage.update(signals.keys())
        events = signals.get("context", {}).get("events", [])
        if len({e["side"] for e in events if e["kind"] == "Escalação"}) == 2:
            coverage["lineups"] += 1
            signals["lineups"] = dict(
                events=[e for e in events if e["kind"] == "Escalação"]
            )
        new = {
            k: v
            for k, v in signals.items()
            if ((m["id"], m["kickoff"]), phase, k) not in seen
        }
        if not refresh or not new:
            continue
        p = m["models"]["Poisson"]
        forecast = {}
        for k, s in new.items():
            if k in ("context", "lineups"):
                continue
            q = (
                s["values"]
                if k == "market"
                else candidate(train[k, phase], s["values"], p, models, (k, phase))
            )
            if q is not None:
                forecast[k] = q
        additions.append(
            dict(
                id=m["id"],
                kickoff=m["kickoff"],
                phase=phase,
                league=m["league"],
                at=now.isoformat(),
                recorded=m["recorded"],
                version=m["version"],
                signals=new,
                p=p,
                forecast=forecast,
            )
        )
    if additions:
        LOG.parent.mkdir(exist_ok=True, parents=True)
        with LOG.open("a", encoding="utf-8") as f:
            for e in additions:
                f.write(
                    json.dumps(
                        e, ensure_ascii=False, allow_nan=False, separators=(",", ":")
                    )
                    + "\n"
                )
    return dict(
        version="1",
        coverage=dict(coverage),
        eligible=len(future),
        sourceStatus=status,
        archived=len(obs) + sum("signals" in e for e in additions),
        settled=len(settled),
        conflicts=len(conflicts),
        warmup=WARMUP,
        metrics=[metrics(k, h, rows) for (k, h), rows in sorted(evaluated.items())],
    )
