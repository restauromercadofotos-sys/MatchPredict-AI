"""Coleta, validação temporal e publicação estática do MatchPredict."""

from collections import defaultdict
from datetime import datetime, timedelta, UTC, date
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import math
import sys
import time
import unicodedata
import urllib.request

import brazil, news, extras, openliga, wiki
import web_sources
import daily, integrity, repairs, prospective, shadow, signals, inplay, multiple_checks
from models import fit
from context_feed import collect

SP = ZoneInfo("America/Sao_Paulo")
LEAGUES = {
    "en.1": ("Premier League", "London"),
    "es.1": ("La Liga", "Madrid"),
    "de.1": ("Bundesliga", "Berlin"),
    "it.1": ("Serie A", "Rome"),
}
MODEL = "Poisson"
VERSION = "1.0"
PUBLIC = Path("public/data.json")
LEDGER = Path("ledger.json")
META = Path("data/sources.json")


def save(path, obj):
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    )
    temp.replace(path)


def normalize(name):
    return " ".join(unicodedata.normalize("NFC", name).split())


def parse(raw, code, season):
    league, city = LEAGUES[code]
    seen = {}
    for m in raw["matches"]:
        home, away = map(normalize, (m["team1"], m["team2"]))
        if home.casefold() == away.casefold() or not home or not away:
            raise ValueError("Equipe inválida")
        key = "|".join([code, season, home.casefold(), away.casefold()])
        uid = hashlib.sha256(key.encode()).hexdigest()[:20]
        goals = m.get("score", {})
        if isinstance(goals, dict):
            goals = goals.get("ft", [None, None])
        h, a = goals
        if goals != [None, None] and any(type(x) != int or x < 0 for x in goals):
            raise ValueError("Placar inválido")
        day = date.fromisoformat(m["date"])
        stamp = clock = None
        if m.get("time"):
            local = datetime.strptime(m["date"] + " " + m["time"], "%Y-%m-%d %H:%M")
            instant = local.replace(tzinfo=ZoneInfo("Europe/" + city)).astimezone(SP)
            stamp, day, clock = (
                instant.astimezone(UTC).isoformat(),
                instant.date(),
                instant.strftime("%H:%M"),
            )
        row = dict(
            id=uid,
            league=league,
            home=home,
            away=away,
            h=h,
            a=a,
            date=str(day),
            time=clock,
            kickoff=stamp,
        )
        if uid in seen and seen[uid] != row:
            raise ValueError("Duplicata conflitante")
        seen[uid] = row
    return list(seen.values())


def download(url):
    for attempt in range(3):
        try:
            time.sleep(0.4 * 2**attempt)
            with urllib.request.urlopen(url, timeout=20) as response:
                return json.loads(response.read(3000000))
        except (OSError, ValueError):
            if attempt == 2:
                raise


def load(now, refresh):
    meta = json.loads(META.read_text()) if META.exists() else {}
    by_league = defaultdict(list)
    start = now.year - int(now.month < 7)
    for code in LEAGUES:
        for year in range(2024, start + 1):
            season = f"{year}-{(year+1)%100:02}"
            path = Path(f"data/{code}-{season}.json")
            url = f"https://raw.githubusercontent.com/openfootball/football.json/master/{season}/{code}.json"
            if refresh and (year == start or not path.exists()):
                try:
                    raw = download(url)
                except (ValueError, OSError):
                    if not path.exists():
                        raise
                    raw = None
                    meta[path.name]["stale"] = True
                    print("Preservado cache", code, season)
                    by_league[code].extend(
                        parse(json.loads(path.read_text()), code, season)
                    )
                    continue
                fresh = parse(raw, code, season)
                if len(fresh) != (306 if code == "de.1" else 380):
                    raise ValueError("Calendário incompleto")
                if path.exists():
                    old = parse(json.loads(path.read_text()), code, season)
                    if not {r["id"] for r in old if r["h"] != None} <= {
                        r["id"] for r in fresh if r["h"] != None
                    }:
                        raise ValueError("Perda de placares")
                save(path, raw)
                meta[path.name] = dict(url=url, collected=datetime.now(UTC).isoformat())
            by_league[code].extend(parse(json.loads(path.read_text()), code, season))
    if refresh:
        save(META, meta)
    return by_league, meta


def stats(history, row, side):
    team = row[side]
    games = [r for r in history if team in (r["home"], r["away"])]
    gf = ga = 0
    venue = [0, 0, 0]
    form = []
    for g in games:
        x, y = (g["h"], g["a"]) if g["home"] == team else (g["a"], g["h"])
        gf += x
        ga += y
        i = 0 if x > y else 1 if x == y else 2
        form.append("VED"[i])
        if g[side] == team:
            venue[i] += 1
    rest = (
        (date.fromisoformat(row["date"]) - date.fromisoformat(games[-1]["date"])).days
        if games
        else None
    )
    return dict(n=len(games), gf=gf, ga=ga, venue=venue, form=form[-5:], rest=rest)


def snapshot(row, history, predict, recorded=None):
    base = {k: v for k, v in row.items() if k not in ("h", "a")}
    h2h = [
        f"{g['date']} · {g['home']} {g['h']} × {g['a']} {g['away']}"
        for g in history
        if {g["home"], g["away"]} == {row["home"], row["away"]}
    ]
    models = predict(row["home"], row["away"])
    for p in models.values():
        if len(p) != 3 or not all(0 < x < 1 for x in p) or abs(sum(p) - 1) > 1e-9:
            raise ArithmeticError("1X2 inválido")
    return dict(
        **base,
        stats=[stats(history, row, s) for s in ("home", "away")],
        h2h=h2h[-5:][::-1],
        p=models[MODEL],
        models=models,
        recorded=recorded,
        result=None,
        version=VERSION,
        trainedThrough=history[-1]["date"],
        kind="live" if recorded else "backtest",
    )


def evaluate(samples):
    bins = defaultdict(list)
    hits = brier = loss = rps = 0
    for p, y in samples:
        hits += int(p.index(max(p)) == y)
        loss -= math.log(p[y])
        rps += ((p[0] - (y == 0)) ** 2 + (p[2] - (y == 2)) ** 2) / 2
        for i, x in enumerate(p):
            brier += (x - (i == y)) ** 2
            bins[int(10 * x)].append((x, int(i == y)))
    n = len(samples)
    points = [
        dict(n=len(b), p=sum(x for x, _ in b) / len(b), y=sum(y for _, y in b) / len(b))
        for _, b in sorted(bins.items())
    ]
    return dict(
        n=n, accuracy=hits / n, brier=brier / n, loss=loss / n, rps=rps / n, bins=points
    )


def record(ledger, match, rescheduled=False):
    if match["recorded"] >= match["kickoff"]:
        raise ValueError("Previsão tardia")
    versions = ledger.setdefault(match["id"], [])
    if (
        versions
        and versions[-1]["kickoff"] <= match["recorded"]
        and not (rescheduled and match["kickoff"] > versions[-1]["kickoff"])
    ):
        return
    if not versions or any(
        match[k] != versions[-1][k]
        for k in ("kickoff", "models", "trainedThrough", "stale", "version")
    ):
        versions.append(match)


def score_sample(samples, item):
    y = daily.journal.outcome(item["result"])
    for model, p in item["models"].items():
        samples[item["league"], model, item["kind"], item["version"]].append((p, y))


def run(refresh):
    now = datetime.now(UTC)
    data, meta = load(now, refresh)
    meta.update(openliga.enrich(data, refresh, download, save))
    meta.update(wiki.enrich(data, refresh))
    domestic = brazil.load(refresh)
    data.update(domestic)
    if Path("data/br/sources.json").exists():
        meta.update(json.loads(Path("data/br/sources.json").read_text()))
    now = datetime.now(UTC)
    today = str(now.astimezone(SP).date())
    ledger = json.loads(LEDGER.read_text())
    changes = repairs.apply(data)
    for change in changes["changes"]:
        if "h" in change["fields"]:
            for r in data["it.1"]:
                if r["id"] == change["id"]:
                    r["origin"] = "Conferência manual"
    previous = json.loads(PUBLIC.read_text()) if PUBLIC.exists() else {}
    verified = {
        m["id"]: (m["kickoff"], m["result"])
        for m in previous.get("matches", [])
        if m.get("result")
    }
    quality = integrity.monitor(data, meta, now, refresh, legacy=verified)
    quality["repairs"] = changes
    by_league = {x["league"]: x for x in quality["leagues"]}
    replay = []
    settled_history = []
    samples = defaultdict(list)
    matches = []
    coverage = {}
    agenda = []
    for code, rows in data.items():
        if not rows:
            continue
        league = rows[0]["league"]
        for row in rows:
            if (
                today
                <= row["date"]
                <= str(date.fromisoformat(today) + timedelta(days=14))
            ):
                agenda.append(
                    {k: v for k, v in row.items() if k not in ("h", "a")}
                    | dict(
                        result=(
                            f"{row['h']} × {row['a']}"
                            if daily.confirmed(row, now)
                            else None
                        )
                    )
                )
        rows.sort(key=lambda r: (r["date"], r["time"] or "", r["id"]))
        history = [r for r in rows if r["date"] < today and daily.confirmed(r, now)]
        if not history:
            continue
        settled_history.extend(history)
        late = sum(
            r["h"] == None
            and r["date"] < str(date.fromisoformat(today) - timedelta(days=2))
            for r in rows
        )
        stale = (
            by_league[league]["stale"]
            or late > 0
            or (now.date() - date.fromisoformat(history[-1]["date"])).days > 30
        )
        coverage[league] = dict(
            last=history[-1]["date"],
            late=late,
            missingTime=sum(not r["time"] for r in rows),
            n=len(history),
        )
        start = (
            today[:4] + "-01-01"
            if code in domestic
            else str(int(today[:4]) - int(today[5:7] < "07")) + "-07-01"
        )
        table = daily.standings(history, start)
        monthly = {}
        live = fit(history)
        for row in rows:
            if not row["kickoff"]:
                continue
            uid = row["id"]
            if (
                now.isoformat()
                < row["kickoff"]
                <= (now + timedelta(days=14)).isoformat()
                and row["h"] == None
            ):
                current = snapshot(row, history, live, datetime.now(UTC).isoformat())
                current["stale"] = stale
                if refresh and current["recorded"] < current["kickoff"]:
                    record(
                        ledger, current, rescheduled=uid not in verified and not stale
                    )
            past = None
            if (
                row["date"] >= ("2026-01-01" if code in domestic else "2025-07-01")
                and row["date"] < today
                and daily.confirmed(row, now)
            ):
                month = row["date"][:7]
                if month not in monthly:
                    prior = [r for r in history if r["date"][:7] < month]
                    if not prior:
                        continue
                    monthly[month] = prior, fit(prior)
                past = snapshot(row, *monthly[month])
                past["result"] = f"{row['h']} × {row['a']}"
                replay.append(past)
                score_sample(samples, past)
            valid = [
                v
                for v in ledger.get(uid, [])
                if v["kickoff"] == row["kickoff"] and v["recorded"] < row["kickoff"]
            ]
            if valid:
                item = valid[-1].copy()
            elif past:
                item = past
            else:
                continue
            if item["kind"] == "live" and row["date"] >= today:
                item["windows"] = [
                    daily.form(row[t], history) for t in ("home", "away")
                ]
                item["standings"] = [table.get(row[t]) for t in ("home", "away")]
            if daily.confirmed(row, now):
                item["result"] = f"{row['h']} × {row['a']}"
                if item["kind"] == "live" and not item.get("stale"):
                    score_sample(samples, item)
            matches.append(item)
    metrics = [
        dict(league=l, model=m, kind=k, version=v, **evaluate(s))
        for (l, m, k, v), s in samples.items()
    ]
    teams = sorted(
        {
            m[t]
            for m in matches
            if m["kickoff"] > now.isoformat()
            for t in ("home", "away")
        }
    )
    events = collect(teams) if refresh else {}
    if refresh:
        clubteams = {
            r[t]
            for rows in domestic.values()
            for r in rows
            if r["date"][:4] == today[:4]
            for t in ("home", "away")
        }
        for team, articles in news.collect(sorted(clubteams.union(teams))).items():
            if articles:
                existing = events.setdefault(team, [])
                existing.extend(
                    e
                    for e in articles
                    if e["source"] not in {x["source"] for x in existing}
                )
        details = extras.collect(agenda)
        previous = json.loads(PUBLIC.read_text()) if PUBLIC.exists() else {}
        for team, links in previous.get("events", {}).items():
            if not events.get(team) and news.identify(team):
                events[team] = [
                    dict(e, stale=True)
                    for e in links
                    if e.get("collectedAt", "") > (now - timedelta(days=1)).isoformat()
                ]
    else:
        last = json.loads(PUBLIC.read_text()) if PUBLIC.exists() else {}
        events = last.get("events", {})
        details = last.get("details", {})
    # Only attach editorial notes to their exact fixture, on match day.
    reviewed = json.loads(Path("data/reviewed.json").read_text())
    for fixture in agenda:
        uid = fixture["id"]
        if uid not in reviewed or fixture["date"] != today:
            continue
        for team, notes in reviewed[uid].items():
            if team not in (fixture["home"], fixture["away"]):
                continue
            existing = details.setdefault(uid, {}).setdefault(team, [])
            if any(not n.get("editorial") for n in existing):
                continue
            details[uid][team] = notes
    result = dict(
        agenda=agenda,
        web=web_sources.enrich(matches, events, refresh),
        details=details,
        integrity=quality,
        updated=max(x["collected"] for x in meta.values()),
        stale=not refresh
        or any(x["stale"] for x in quality["leagues"])
        or bool(changes["conflicts"] or changes["missing"])
        or any(c["late"] for c in coverage.values())
        or any(x.get("stale") for x in meta.values())
        or any(m.get("stale") and not m["result"] for m in matches),
        sources=meta,
        coverage=coverage,
        events=events,
        model=MODEL,
        matches=sorted(matches, key=lambda m: m["kickoff"]),
        metrics=metrics,
    )
    replay.sort(key=lambda m: m["kickoff"])
    production = [m for m in matches if m["kind"] == "live"]
    combined = replay + production
    daily.optimize(result, refresh, replay)
    result["shadow"] = shadow.evaluate(
        combined, datetime.now(UTC), history=settled_history
    )
    result["prospective"] = prospective.evaluate(result, datetime.now(UTC), refresh)
    result["signals"] = signals.evaluate(result, datetime.now(UTC), refresh)
    result["multipleChecks"] = multiple_checks.evaluate({"matches": replay})
    result["inplay"] = inplay.evaluate(combined, datetime.now(UTC), refresh)
    print(
        "Validação",
        len(replay),
        len(production),
        changes["applied"],
        len(result["shadow"]["forecasts"]),
        result["prospective"]["counts"],
    )
    if refresh:
        save(LEDGER, ledger)
    save(PUBLIC, result)
    print(coverage, len(matches))
    report(result, samples)


def report(data, samples):
    pooled = defaultdict(list)
    for (league, model, kind, version), values in samples.items():
        if kind == "backtest":
            pooled[model].extend(values)
    lines = [
        "# Validação retrospectiva · v1.0",
        "",
        "Coleta mais recente em UTC — " + data["updated"],
        "",
        "Treino inicial em 2024/25 na Europa e 2025 no Brasil. Avaliação mensal expansiva desde julho de 2025 na Europa e janeiro de 2026 no Brasil. Cada modelo usa os mesmos jogos. As médias gerais ponderam cada partida igualmente.",
        "",
        "| Liga | Modelo | N | Acurácia | Brier | Log Loss |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for m in [
        dict(league="Todas", model=k, **evaluate(v)) for k, v in pooled.items()
    ] + [m for m in data["metrics"] if m["kind"] == "backtest"]:
        lines.append(
            f"| {m['league']} | {m['model']} | {m['n']} | {m['accuracy']:.2%} | {m['brier']:.5f} | {m['loss']:.5f} |"
        )
    lines += [
        "",
        "## Calibração de Poisson",
        "",
        "Cada partida contribui com três previsões binárias, agrupadas por décimo.",
        "",
        "| Estimada | Observada | N |",
        "|---:|---:|---:|",
    ]
    for b in evaluate(pooled[MODEL])["bins"]:
        lines.append(f"| {b['p']:.2%} | {b['y']:.2%} | {b['n']} |")
    lines += ["", "## Cobertura", ""]
    for l, c in data["coverage"].items():
        lines.append(
            f"- {l} — {c['n']} placares até {c['last']}. {c['missingTime']} jogos sem hora no arquivo e {c['late']} sem placar há mais de dois dias em todas as temporadas."
        )
    lines += [
        "",
        "O corte considera a data do jogo. Os arquivos atuais podem conter correções retroativas e não permitem reconstruir o instante original de publicação. Não há evidência prospectiva de superioridade. Jogos sem hora ou resultado não entram no teste. A ausência de odds impede comparação com o mercado. Nenhum ensemble foi promovido.",
    ]
    lines += [
        "",
        "## Candidatos em paralelo",
        "",
        "Amostra comum após aquecimento. Nenhum candidato altera as probabilidades de produção.",
        "",
        "| Modelo | N | Log Loss | Brier | RPS | Δ Log Loss |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in data["shadow"]["metrics"]:
        if row["league"] == "Todas":
            lines.append(
                f"| {row['model']} | {row['n']} | {row['loss']:.5f} | {row['brier']:.5f} | {row['rps']:.5f} | {row['delta']:+.5f} |"
            )
    lines += ["", "## Previsões prospectivas", ""]
    for k, c in data["prospective"]["counts"].items():
        lines.append(
            f"- {k} · {c['recorded']} partidas registradas e {c['settled']} conferidas."
        )
    Path("VALIDATION.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    try:
        run("--refresh" in sys.argv)
    except Exception:
        if PUBLIC.exists():
            previous = json.loads(PUBLIC.read_text())
            previous["stale"] = True
            save(PUBLIC, previous)
        raise
