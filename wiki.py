"""Agenda 2026/27 nas páginas de futebol da Wikipédia. Ver WIKI.md."""

from datetime import datetime, UTC
from pathlib import Path
from zoneinfo import ZoneInfo
import urllib.request, html, re, json

CACHE = Path("data/wiki")
URLS = {
    "es.1": "https://es.wikipedia.org/wiki/Primera_Divisi%C3%B3n_de_Espa%C3%B1a_2026-27",
    "it.1": "https://es.wikipedia.org/wiki/Serie_A_(Italia)_2026-27",
    "it.results": "https://it.wikipedia.org/wiki/Serie_A_2026-2027",
}
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
NAMES = {
    "es.1": dict(
        zip(
            "Athletic Club|C. A. Osasuna|Atlético de Madrid|Deportivo Alavés|Elche C. F.|F. C. Barcelona|Getafe C. F.|Levante U. D.|Málaga C. F.|R. C. Celta de Vigo|Deportivo de A Coruña|R. C. D. Espanyol|Rayo Vallecano|Real Betis Balompié|Real Madrid C. F.|Racing de Santander|Real Sociedad|Sevilla F. C.|Valencia C. F.|Villarreal C. F.".split(
                "|"
            ),
            "Athletic Club|CA Osasuna|Club Atlético de Madrid|Deportivo Alavés|Elche CF|FC Barcelona|Getafe CF|Levante UD|Málaga CF|RC Celta de Vigo|RC Deportivo La Coruña|RCD Espanyol de Barcelona|Rayo Vallecano de Madrid|Real Betis Balompié|Real Madrid CF|Real Racing Club de Santander|Real Sociedad de Fútbol|Sevilla FC|Valencia CF|Villarreal CF".split(
                "|"
            ),
            strict=True,
        )
    ),
    "it.1": dict(
        zip(
            "Milan Monza Fiorentina Roma Atalanta Bologna Cagliari Como Inter Frosinone Genoa Juventus Parma Lazio Napoli Torino Lecce Sassuolo Udinese Venezia".split(),
            "AC Milan|AC Monza|ACF Fiorentina|AS Roma|Atalanta BC|Bologna FC 1909|Cagliari Calcio|Como 1907|FC Internazionale Milano|Frosinone Calcio|Genoa CFC|Juventus FC|Parma Calcio 1913|SS Lazio|SSC Napoli|Torino FC|US Lecce|US Sassuolo Calcio|Udinese Calcio|Venezia FC".split(
                "|"
            ),
            strict=True,
        )
    ),
}
NAMES["it.1"]["Inter Milán"] = NAMES["it.1"]["Inter"]


def extract(s):
    for table in re.split(r">Visitante\s*</th>", s)[1:]:
        carried = {}
        for tr in re.findall(
            r"<tr\b[^>]*>(.*?)</tr>", table.split("</table>")[0], re.S
        ):
            fields = {}
            for i, (n, v) in list(carried.items()):
                fields[i] = v
                if n == 1:
                    del carried[i]
                else:
                    carried[i] = n - 1, v
            i = 0
            for attrs, body in re.findall(r"<td\b([^>]*)>(.*?)</td>", tr, re.S):
                while i in fields:
                    i += 1
                if i > 5:
                    break
                body = re.sub(r"<sup\b.*?</sup>", "", body, flags=re.S)
                fields[i] = " ".join(
                    html.unescape(re.sub(r"<[^>]+>", "", body)).split()
                )
                n = re.search('rowspan="(\\d+)"', attrs)
                if n and int(n[1]) > 1:
                    carried[i] = int(n[1]) - 1, fields[i]
            if len(fields) >= 5:
                yield [fields.get(i, "") for i in range(6)]


def parse(key, s):
    out = {}
    if key == "it.results":
        names = NAMES["it.1"]
        for a, b, h, v in re.findall(
            r"<td\b[^>]*>([A-Za-z]+)-([A-Za-z]+)</td>\s*<td\b[^>]*>(\d{1,2})-(\d{1,2})</td>",
            s.split('id="Calendario"')[-1],
        ):
            if a in names and b in names:
                out[names[a], names[b]] = dict(h=int(h), a=int(v))
        return out
    names = NAMES[key]
    zone = ZoneInfo("Europe/Madrid" if key == "es.1" else "Europe/Rome")
    for home, score, away, _, day, clock in extract(s):
        if (
            home not in names
            or away not in names
            or not re.fullmatch(r"\d\d?:\d\d", clock)
        ):
            continue
        match = re.fullmatch(r"(\d+) de ([a-z]+)(?: de \d{4})?", day)
        if not match or match[2] not in MONTHS:
            continue
        month = MONTHS.index(match[2]) + 1
        local = datetime(
            2026 + int(month < 7),
            month,
            int(match[1]),
            *map(int, clock.split(":")),
            tzinfo=zone
        )
        br = local.astimezone(ZoneInfo("America/Sao_Paulo"))
        row = dict(
            kickoff=local.astimezone(UTC).isoformat(),
            date=str(br.date()),
            time=br.strftime("%H:%M"),
        )
        goals = re.fullmatch(r"(\d{1,2})\s*[–−-]\s*(\d{1,2})", score)
        if goals:
            row.update(h=int(goals[1]), a=int(goals[2]))
        out[names[home], names[away]] = row
    return out


def read(key, refresh):
    path = CACHE / (key + ".json")
    url = URLS[key]
    old = (
        json.loads(path.read_text())
        if path.exists()
        else dict(rows=[], url=url, collected="", stale=True)
    )
    if refresh:
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "MatchPredictAI/1.0 (https://github.com/restauromercadofotos-sys/MatchPredict-AI)"
                },
            )
            with urllib.request.urlopen(req, timeout=14) as f:
                parsed = parse(key, f.read(5000000).decode())
            if len(parsed) < max(70, len(old["rows"])):
                raise ValueError("Cobertura reduzida")
            result = dict(
                rows=[[a, b, g] for (a, b), g in parsed.items()],
                url=url,
                collected=datetime.now(UTC).isoformat(),
                stale=False,
                license="CC BY-SA 4.0",
            )
            CACHE.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(result, ensure_ascii=False))
            tmp.replace(path)
            return result
        except (ValueError, OSError, KeyError):
            old["stale"] = True
    return old


def enrich(data, refresh):
    meta = {}
    for key in URLS:
        league = "it.1" if key == "it.results" else key
        if league not in data:
            continue
        records = read(key, refresh)
        lookup = {
            (r["home"], r["away"]): r
            for r in data[league]
            if "2026-07-01" <= r["date"] < "2027-07-01"
        }
        for a, b, fields in records.pop("rows"):
            r = lookup.get((a, b))
            if r is None:
                continue
            if (
                "h" in fields
                and r["h"] is not None
                and (r["h"], r["a"]) != (fields["h"], fields["a"])
            ):
                continue
            r.update(fields)
            if "h" in fields:
                r["origin"] = "Wiki-" + key
        meta["Wiki-" + key] = records
    return meta
