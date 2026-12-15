"""Rastreabilidade de calendário e resultados, sem retroagir a data de descoberta."""

from datetime import datetime, timedelta, UTC
from pathlib import Path
from zoneinfo import ZoneInfo
import journal
import os

SP = ZoneInfo("America/Sao_Paulo")
LOG = Path("data/validation/results.jsonl")


def source_keys(code, year):
    if code.startswith("Brasileirão"):
        return [code[-1] + str(year)]
    keys = [f"{code}-{year}-{(year + 1) % 100:02}.json"]
    if year >= 2026 and code in ("en.1", "de.1"):
        keys.append(f"openliga-{'pl' if code=='en.1' else 'bl1'}-{year}.json")
    if year == 2026 and code in ("it.1", "es.1"):
        keys.append("Wiki-" + code)
        if code == "it.1":
            keys.append("Wiki-it.results")
    return keys


def monitor(data, meta, now, refresh, path=LOG, legacy=None):
    entries, prev = journal.read_log(path)
    latest = {e["id"]: e for e in entries}
    revisions = sum(e["type"] == "revision" for e in entries)
    additions, leagues, seen = [], [], set()
    today = now.astimezone(SP).date()
    for code, rows in data.items():
        if not rows:
            continue
        domestic = code.startswith("Brasileirão")
        yr = today.year - int(not domestic and today.month < 7)
        required = source_keys(code, yr)
        times = [meta.get(k, {}).get("collected") for k in required]
        oldest = min(times) if all(times) else None
        stale = (
            not oldest
            or not timedelta(0) <= now - journal.instant(oldest) < timedelta(hours=6)
            or any(meta.get(k, {}).get("stale") for k in required)
        )
        info = dict(
            league=rows[0]["league"],
            lastCollected=oldest,
            stale=bool(stale),
            missingScores=0,
            missingTime=0,
            provisional=0,
            sources=required,
        )
        for r in rows:
            uid = r["id"]
            if uid in seen:
                raise ValueError("ID de partida repetido")
            seen.add(uid)
            start = journal.instant(r["kickoff"]) if r["kickoff"] else None
            if r["date"] < str(today):
                info["missingTime"] += int(not start)
                info["missingScores"] += int(
                    r["h"] is None and (not start or now > start + timedelta(hours=4))
                )
            if not start or start > now + timedelta(days=15):
                if r["h"] is not None:
                    r["h"] = r["a"] = None
                continue
            season = int(r["date"][:4]) - int(not domestic and r["date"][5:7] < "07")
            keys = source_keys(code, season)
            source = r.get("origin") or keys[0]
            if source == "OpenLigaDB":
                source = keys[-1]
            elif source not in meta and len(keys) > 1:
                source = keys[-1]
            collected = meta.get(source, {}).get("collected")
            if source == "Conferência manual":
                collected = now.isoformat()
            raw = (
                [r["h"], r["a"]] if r["h"] is not None and r["a"] is not None else None
            )
            old = latest.get(uid)
            same = old and old["score"] == raw and old["kickoff"] == r["kickoff"]
            observed = old["firstSeen"] if same else now.isoformat()
            # Arquivos legados só têm a data de ingestão local. Não inferir publicação passada.
            eligible = bool(raw and now >= start + timedelta(minutes=130))
            recent = now - start < timedelta(hours=48)
            known = not old and (legacy or {}).get(uid) == (
                r["kickoff"],
                f"{r['h']} × {r['a']}",
            )
            if eligible and not known and not (same and old["confirmed"]):
                fresh = bool(
                    collected
                    and start + timedelta(minutes=130)
                    <= journal.instant(collected)
                    <= now
                    and not meta.get(source, {}).get("stale")
                )
                stable = (
                    same
                    and old["collected"]
                    and journal.instant(old["collected"])
                    >= start + timedelta(minutes=130)
                    and journal.instant(collected or old["collected"])
                    >= journal.instant(old["collected"]) + timedelta(minutes=15)
                )
                eligible = bool(fresh and (r.get("final90") or stable or not recent))
            if raw and not eligible:
                info["provisional"] += 1
                r["h"] = r["a"] = None
            if not refresh:
                continue
            # Avançar o primeiro carimbo elegível após uma captura parcial.
            checkpoint = (
                raw
                and not eligible
                and same
                and collected
                and (
                    not old["collected"]
                    or journal.instant(old["collected"])
                    < start + timedelta(minutes=130)
                    <= journal.instant(collected)
                )
            )
            if same and old["confirmed"] == eligible and not checkpoint:
                continue
            event = (
                "first"
                if not old
                else (
                    "revision"
                    if old["kickoff"] != r["kickoff"]
                    or old["score"] != raw
                    and old["score"] is not None
                    else (
                        "score"
                        if not same
                        else "confirmation" if eligible else "checkpoint"
                    )
                )
            )
            revisions += event == "revision"
            additions.append(
                dict(
                    type=event,
                    id=uid,
                    league=r["league"],
                    kickoff=r["kickoff"],
                    source=source,
                    commit=os.getenv("GITHUB_SHA", "local"),
                    collected=collected,
                    firstSeen=observed,
                    at=now.isoformat(),
                    score=raw,
                    confirmed=eligible,
                    policy=(
                        "legacy"
                        if known
                        else (
                            "final90"
                            if r.get("final90")
                            else "stability" if recent else "historical"
                        )
                    ),
                )
            )
        leagues.append(info)
    if refresh:
        journal.append(path, additions, prev)
    return dict(
        leagues=leagues,
        revisions=revisions,
        events=len(entries) + len(additions),
        checkedAt=now.isoformat(),
    )
