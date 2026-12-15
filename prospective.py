"""Avaliação de previsões emitidas, separada do replay de arquivos históricos."""

from collections import defaultdict
from datetime import timedelta
from pathlib import Path
import math
import os

import numpy as np
import journal
import shadow

LOG = Path("data/validation/forecasts.jsonl")
HORIZONS = {"24h": 24, "1h": 1, "early": 26}


def in_window(label, kickoff, at):
    cutoff = journal.instant(kickoff) - timedelta(hours=HORIZONS[label])
    if label == "early":
        return at <= cutoff
    return cutoff - timedelta(hours=2) < at <= cutoff


def valid(p):
    return (
        len(p) == 3
        and all(math.isfinite(x) and 0 < x < 1 for x in p)
        and abs(sum(p) - 1) < 1e-8
    )


def evaluate(result, now, refresh, path=LOG):
    entries, prev = journal.read_log(path)
    latest = {}
    scores = {}
    additions = []

    def add(e):
        key = (e["id"], e["kickoff"], e["horizon"])
        if e["type"] == "prediction":
            if not in_window(e["horizon"], e["kickoff"], journal.instant(e["at"])) or (
                e["horizon"] == "early" and key in latest
            ):
                raise ValueError("Emissão fora do horizonte")
            if key in scores or (
                "Poisson" not in e["predictions"]
                or not all(valid(p) for p in e["predictions"].values())
            ):
                raise ValueError("Previsão inválida")
            latest[key] = e
        else:
            if (
                key not in latest
                or e["ref"] != journal.digest(latest[key])
                or journal.outcome(e["score"]) is None
                or journal.instant(e["at"])
                < journal.instant(e["kickoff"]) + timedelta(minutes=130)
            ):
                raise ValueError("Conferência sem previsão correspondente")
            scores[key] = e

    for e in entries:
        add(e)
    live = {m["id"]: m for m in result["matches"] if m["kind"] == "live"}
    version = result["shadow"]["version"]
    if refresh:
        for uid, predictions in result["shadow"]["forecasts"].items():
            m = live[uid]
            if m.get("stale") or m["result"] or journal.instant(m["recorded"]) > now:
                continue
            if not np.allclose(predictions["Poisson"], m["p"], rtol=0, atol=1e-9):
                raise ValueError("Referência divergente")
            for label in HORIZONS:
                key = (uid, m["kickoff"], label)
                if (
                    not in_window(label, m["kickoff"], now)
                    or key in scores
                    or (
                        key in latest
                        and (
                            label == "early"
                            or journal.instant(latest[key]["at"]) >= now
                        )
                    )
                ):
                    continue
                event = dict(
                    type="prediction",
                    id=uid,
                    kickoff=m["kickoff"],
                    league=m["league"],
                    date=m["date"],
                    trainedThrough=m["trainedThrough"],
                    horizon=label,
                    at=now.isoformat(),
                    modelVersion=version,
                    commit=os.getenv("GITHUB_SHA", "local"),
                    predictions=predictions,
                    entrant=result["shadow"].get("entrants", {}).get(uid, False),
                )
                if (
                    m.get("market")
                    and m.get("quotedAt")
                    and timedelta(0)
                    <= now - journal.instant(m["quotedAt"])
                    < timedelta(hours=1)
                ):
                    event.update(
                        market=m["market"], book=m["book"], quotedAt=m["quotedAt"]
                    )
                add(event)
                additions.append(event)
        for key, e in latest.items():
            m = live.get(e["id"])
            if (
                not m
                or m["kickoff"] != e["kickoff"]
                or not m["result"]
                or scores.get(key, {}).get("score") == m["result"]
            ):
                continue
            event = dict(
                type="revision" if key in scores else "result",
                id=m["id"],
                kickoff=m["kickoff"],
                horizon=e["horizon"],
                at=now.isoformat(),
                score=m["result"],
                ref=journal.digest(e),
            )
            add(event)
            additions.append(event)
        journal.append(path, additions, prev)
    report = dict(
        metrics=[],
        entrantMetrics=[],
        counts={},
        version=version,
        market=[],
        events=len(entries) + len(additions),
    )
    for horizon in HORIZONS:
        subset = {
            k: e
            for k, e in latest.items()
            if k[2] == horizon and e["modelVersion"] == version
        }
        samples = defaultdict(list)
        for key, e in subset.items():
            m = live.get(key[0])
            if (
                key not in scores
                or not m
                or m["kickoff"] != key[1]
                or scores[key]["score"] != m["result"]
            ):
                continue
            for league in ("Todas", e["league"]):
                samples[league].append((e, journal.outcome(scores[key]["score"])))
        report["counts"][horizon] = dict(
            recorded=len(subset), settled=len(samples["Todas"])
        )
        if horizon == "1h":
            report["protocol"] = protocol(samples["Todas"], now)
        for league, rows in samples.items():
            for group in ("metrics", "market", "entrantMetrics"):
                market = group == "market"
                pairs = [
                    (e, y)
                    for e, y in rows
                    if (
                        group == "metrics"
                        or market
                        and e.get("market")
                        or group == "entrantMetrics"
                        and e.get("entrant")
                    )
                ]
                if not pairs:
                    continue
                keys = set.intersection(*(set(e["predictions"]) for e, y in pairs))
                preds = {
                    k: np.array([e["predictions"][k] for e, y in pairs])
                    for k in sorted(keys)
                }
                if market:
                    preds["Mercado sem margem"] = np.array(
                        [e["market"] for e, y in pairs]
                    )
                metrics = shadow.paired_metrics(
                    league,
                    np.array([e["date"][:7] for e, y in pairs]),
                    preds,
                    np.array([y for e, y in pairs]),
                )
                report[group].extend(dict(a, horizon=horizon) for a in metrics)
    return report


def protocol(samples, now):
    """Dois blocos fechados de oito meses, sem otimização nos dados de avaliação."""
    candidate = "Histórico curto"
    local = now.astimezone(shadow.SP)
    month = local.year * 12 + local.month
    first = 2027 * 12 + 1
    blocks = []
    for i in range(2):
        start = first + 8 * i
        limit = start + 8
        block = dict(
            first=f"{(start-1)//12}-{(start-1)%12+1:02}", closed=month >= limit
        )
        blocks.append(block)
        if not block["closed"]:
            continue
        items = [
            (e, y)
            for e, y in samples
            if start <= int(e["date"][:4]) * 12 + int(e["date"][5:7]) < limit
            and candidate in e["predictions"]
        ]
        block["n"] = len(items)
        if not items:
            block["pass"] = False
            continue

        def compare(rows):
            models = {
                k: np.array([e["predictions"][k] for e, y in rows])
                for k in ("Poisson", candidate)
            }
            a, b = list(
                shadow.paired_metrics(
                    "Todas",
                    np.array([e["date"][:7] for e, y in rows]),
                    models,
                    np.array([y for e, y in rows]),
                )
            )
            return b, all(b[k] <= a[k] for k in ("brier", "rps", "ece"))

        b, safe = compare(items)
        leagues = {e["league"] for e, y in items}
        checks = {
            lg: compare([(e, y) for e, y in items if e["league"] == lg])[1]
            for lg in sorted(leagues)
        }
        block.update(metrics=b, leagues=checks)
        block["pass"] = bool(
            safe
            and len(checks) == 6
            and all(checks.values())
            and b["months"] == 8
            and b["n"] >= 500
            and b["wins"] >= 5
            and b["delta"] <= -0.001
            and b["hi"] < 0
        )
    return dict(
        candidate=candidate,
        horizon="1h",
        blocks=blocks,
        review=all(b.get("pass", False) for b in blocks),
        automatic=False,
    )
