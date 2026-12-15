"""Reconciliar jogos da OpenLigaDB com os identificadores do OpenFootball."""

from datetime import datetime, UTC
from pathlib import Path
import json, re
from zoneinfo import ZoneInfo


def key(team):
    return re.sub(
        r"\b(afc|fc|1899)\b|\W", "", team.lower().replace("F.C.".lower(), "fc")
    ).strip()


def normalize(games, rows):
    pairs = {(key(x["home"]), key(x["away"])): x for x in rows}
    out = {}
    for game in games:
        a, b = [key(game[t]["teamName"]) for t in ("team1", "team2")]
        row = pairs.get((a, b))
        if not row:
            continue
        instant = datetime.fromisoformat(game["matchDateTimeUTC"]).astimezone(UTC)
        local = instant.astimezone(ZoneInfo("America/Sao_Paulo"))
        delta = dict(
            date=str(local.date()),
            time=local.strftime("%H:%M"),
            kickoff=instant.isoformat(),
            origin="OpenLigaDB",
            sourceID=game["matchID"],
        )
        if game["matchIsFinished"]:
            for score in game["matchResults"]:
                if score.get("resultTypeKind") == "After90Minutes":
                    h, d = score["pointsTeam1"], score["pointsTeam2"]
                    if all(type(i) == int and i >= 0 for i in (h, d)):
                        delta.update(h=h, a=d, final90=True)
        if row["id"] in out:
            raise ValueError("Duplicata")
        out[row["id"]] = delta
    return out


def enrich(data, refresh, download, save):
    meta = {}
    for code, slug in [("en.1", "pl"), ("de.1", "bl1")]:
        for year in range(2026, datetime.now(UTC).year + 1):
            rows = [x for x in data[code] if f"{year}-07" <= x["date"] < f"{year+1}-07"]
            if not rows:
                continue
            url = f"https://api.openligadb.de/getmatchdata/{slug}/{year}"
            path = Path(f"data/openliga-{slug}-{year}.json")
            cached = json.loads(path.read_text()) if path.exists() else {}
            stale = False
            if refresh:
                try:
                    changes = normalize(download(url), rows)
                    if len(changes) != len(rows) or any(
                        "h" in v and "h" not in changes.get(k, {})
                        for k, v in cached.get("rows", {}).items()
                    ):
                        raise ValueError("Cobertura parcial")
                    cached = dict(
                        url=url, collected=datetime.now(UTC).isoformat(), rows=changes
                    )
                    save(path, cached)
                except (ValueError, KeyError, TypeError, OSError):
                    stale = True
                    print("OpenLigaDB indisponível", slug, year)
            if cached:
                meta[path.name] = dict(
                    url=url,
                    collected=cached["collected"],
                    stale=stale,
                    license="ODbL-1.0",
                )
                for row in rows:
                    row.update(cached["rows"].get(row["id"], {}))
    return meta
