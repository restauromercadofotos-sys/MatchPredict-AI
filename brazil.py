"""Calendários brasileiros da Wikipédia em espanhol. Ver BR.md para licença."""

import hashlib
from datetime import datetime, date, UTC
from zoneinfo import ZoneInfo
from html.parser import HTMLParser
import re, json, time
from pathlib import Path
from urllib.request import Request, urlopen

SP = ZoneInfo("America/Sao_Paulo")
CACHE = Path("data/br")
MONTHS = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
SOURCE = (
    "https://es.wikipedia.org/wiki/Campeonato_Brasile%C3%B1o_de_F%C3%BAtbol_Serie_{}_{}"
)
ALIASES = {
    "Avai": "Avaí",
    "Botafogo–SP": "Botafogo-SP",
    "Ferroviaria": "Ferroviária",
    "Operário Ferroviario": "Operário Ferroviário",
    "Operário": "Operário Ferroviário",
    "Botafogo RP": "Botafogo-SP",
    "Athletic Club": "Athletic",
}


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        if tag == "tr" and self.tables:
            self.row = []
            self.tables[-1].append(self.row)
        if tag in ("td", "th") and self.row is not None:
            self.cell = []
            self.span = int(dict(attrs).get("rowspan", "1"))

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append((" ".join("".join(self.cell).split()), self.span))
            self.cell = None
        if tag == "tr":
            self.row = None


def games(html):
    parser = Tables()
    parser.feed(html)
    for table in parser.tables:
        spans = {}
        headers = []
        for i, row in enumerate(table):
            values = [x for x, _ in row]
            if (
                values[:3] == ["Local", "Resultado", "Visitante"]
                and "Fecha" in values
                and "Hora" in values
            ):
                headers = values
                continue
            if not headers:
                continue
            fields = {}
            col = 0
            for value, span in row:
                while (i, col) in spans:
                    col += 1
                for j in range(i, min(i + span, len(table))):
                    spans[j, col] = value
                col += 1
            fields = {key: spans.get((i, k), "") for k, key in enumerate(headers)}
            yield fields


def parse(html, division, year):
    rows = {}
    for g in games(html):
        md = re.match(
            r"(\d{1,2}) de ([a-z]+)", g["Fecha"].replace("setiembre", "septiembre")
        )
        if not md or md[2] not in MONTHS:
            continue
        day = date(year, MONTHS.index(md[2]) + 1, int(md[1]))
        hm = re.fullmatch(r"\d{1,2}:\d{2}", g["Hora"])
        stamp = clock = None
        if hm:
            local = datetime.strptime(f"{day} {hm[0]}", "%Y-%m-%d %H:%M").replace(
                tzinfo=SP
            )
            stamp = local.astimezone(UTC).isoformat()
            clock = local.strftime("%H:%M")
        score = re.fullmatch(r"(\d+)\s*[-–—]\s*(\d+)", g["Resultado"])
        h, a = map(int, score.groups()) if score else (None, None)
        home, away = (
            ALIASES.get(g[k], g[k].removesuffix(" (C)")) for k in ("Local", "Visitante")
        )
        if not home or not away or home == away:
            continue
        uid = hashlib.sha256(
            f"br.{division}|{year}|{home.casefold()}|{away.casefold()}".encode()
        ).hexdigest()[:20]
        record = dict(
            id=uid,
            league="Brasileirão Série " + division,
            home=home,
            away=away,
            h=h,
            a=a,
            date=str(day),
            time=clock,
            kickoff=stamp,
        )
        if uid in rows and rows[uid] != record:
            raise ValueError("Conflito em jogo brasileiro")
        rows[uid] = record
    return list(rows.values())


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf8"
    )
    tmp.replace(path)


def fetch(url):
    req = Request(
        url,
        headers={
            "User-Agent": "MatchPredictAI/1.1 (https://github.com/restauromercadofotos-sys/MatchPredict-AI)"
        },
    )
    time.sleep(1)
    with urlopen(req, timeout=20) as res:
        return res.read(6000000).decode("utf8")


def validate(rows, old):
    if (
        not rows
        or len(rows) > 380
        or len({r[k] for r in rows for k in ("home", "away")}) > 20
    ):
        raise ValueError("Tabela inválida")
    if not {r["id"] for r in old} <= {r["id"] for r in rows}:
        raise ValueError("Perda de jogos")
    if not {r["id"] for r in old if r["h"] is not None} <= {
        r["id"] for r in rows if r["h"] is not None
    }:
        raise ValueError("Perda de resultados")
    if not {r["id"] for r in old if r["time"]} <= {r["id"] for r in rows if r["time"]}:
        raise ValueError("Perda de horários")


def load(refresh):
    path = CACHE / "sources.json"
    sources = json.loads(path.read_text()) if path.exists() else {}
    now = datetime.now(UTC)
    current = now.astimezone(SP).year
    by_league = {}
    for d in "AB":
        league = "Brasileirão Série " + d
        rows = []
        for year in range(2025, current + 1):
            key = f"{d}{year}"
            cache = CACHE / (key + ".json")
            old = json.loads(cache.read_text()) if cache.exists() else []
            info = sources.get(key, {})
            url = SOURCE.format(d, year)
            if (
                refresh
                and (year == current or len(old) < 380)
                and (
                    not info
                    or (now - datetime.fromisoformat(info["collected"])).total_seconds()
                    >= 3 * 3600
                )
            ):
                try:
                    new = parse(fetch(url), d, year)
                    validate(new, old)
                    save(cache, new)
                    old = new
                    sources[key] = dict(
                        url=url,
                        collected=datetime.now(UTC).isoformat(),
                        license="CC BY-SA 4.0",
                        stale=False,
                    )
                except (ValueError, OSError) as e:
                    print(f"Brasil {key} sem atualização: {e}")
                    if info:
                        info["stale"] = True
            rows.extend(old)
        if rows:
            by_league[league] = rows
    if refresh:
        save(path, sources)
    return by_league
