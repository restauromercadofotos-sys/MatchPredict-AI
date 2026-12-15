"""Listas públicas fixas. Publicação de fatos, datas e links, sem textos das matérias."""

from datetime import datetime, UTC, timedelta
import os, re, json, time
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, build_opener
from zoneinfo import ZoneInfo
from lxml import html
from context_feed import norm, NoRedirect, valid_url
from news import EXCLUDE, TOPICS

SP = ZoneInfo("America/Sao_Paulo")
CACHE = Path("data/web.json")
UA = "MatchPredictAI/1.0 (https://github.com/restauromercadofotos-sys/MatchPredict-AI)"
WIKI = "https://en.wikipedia.org/wiki/2026%E2%80%9327_"
BR = "https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_de_2026_-_S%C3%A9rie_"
SOURCES = {
    "wpl": ("Premier League", WIKI + "Premier_League"),
    "wde": ("Bundesliga", WIKI + "Bundesliga"),
    "wit": ("Serie A", WIKI + "Serie_A"),
    "wes": ("La Liga", WIKI + "La_Liga"),
    "wbr": ("Brasileirão Série A", BR + "A"),
    "wbb": ("Brasileirão Série B", BR + "B"),
    "FC_Barcelona": ("FC Barcelona", WIKI + "FC_Barcelona_season"),
    "fla": ("Flamengo", "https://www.flamengo.com.br/noticias/futebol"),
    "inter": ("Internacional", "https://internacional.com.br/noticias"),
    "flu": ("Fluminense", "https://www.fluminense.com.br/noticias"),
}
ALIASES = dict(
    zip(
        "Alavés|Athletic Bilbao|Atlético Madrid|Celta Vigo|Deportivo A Coruña|Racing Santander|Bayer Leverkusen|Bayern Munich|Union Berlin|SV Elversberg|Mainz 05|SC Paderborn|TSG Hoffenheim|Inter Milan|Red Bull Bragantino|Operário-PR|Sport|Schalke 04|Rayo Vallecano|Real Betis|Espanyol|Villarreal".split(
            "|"
        ),
        "Deportivo Alavés|Athletic Club|Club Atlético de Madrid|RC Celta de Vigo|RC Deportivo La Coruña|Real Racing Club de Santander|Bayer 04 Leverkusen|FC Bayern München|1. FC Union Berlin|SV 07 Elversberg|1. FSV Mainz 05|SC Paderborn 07|TSG 1899 Hoffenheim|FC Internazionale Milano|Bragantino|Operário Ferroviário|Sport Recife|FC Schalke 04|Rayo Vallecano de Madrid|Real Betis Balompié|RCD Espanyol de Barcelona|Villarreal CF".split(
            "|"
        ),
        strict=True,
    )
)


def key(name):
    return re.sub(
        r"^(ac|as|afc|fc|us|ca|rcd|sv|ud|cf|ss|ssc|acf) | (fc|afc|cf|ud|de futbol|bc|calcio|calcio 1913|cfc|fc 1909|1907)$",
        "",
        norm(name),
    )


def resolve(name, teams):
    wanted = ALIASES.get(name, name)
    if wanted in teams:
        return wanted
    choices = [t for t in teams if key(t) == key(wanted)]
    return choices[0] if len(choices) == 1 else None


def get(url, local):
    if url not in [u for _, u in SOURCES.values()]:
        raise ValueError("Fonte desconhecida")
    headers = {"User-Agent": UA}
    if local:
        payload = json.dumps(
            dict(
                url=url,
                formats=["rawHtml"],
                onlyMainContent=False,
                timeout=25000,
                headers=headers,
            )
        ).encode()
        req = Request(
            "http://127.0.0.1:3002/v2/scrape",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer local",
            },
        )
    else:
        req = Request(url, headers=headers)
    with build_opener(NoRedirect()).open(req, timeout=32 if local else 16) as response:
        raw = response.read(6000001)
    if len(raw) > 6000000:
        raise ValueError("Página longa")
    if not local:
        return raw.decode()
    body = json.loads(raw)
    if not body.get("success"):
        raise ValueError("Coleta incompleta")
    data = body["data"]
    meta = data.get("metadata", {})
    if (
        meta.get("statusCode", 200) != 200
        or urlsplit(meta.get("url") or url).hostname != urlsplit(url).hostname
    ):
        raise ValueError("Origem inválida")
    return data["rawHtml"]


def text(node):
    return " ".join(" ".join(node.itertext()).split())


def tables(doc):
    for tab in doc.xpath("//table"):
        spans = {}
        rows = []
        for tr in tab.xpath("./tbody/tr|./thead/tr|./tr"):
            row = {i: v for i, (n, v) in spans.items()}
            spans = {i: (n - 1, v) for i, (n, v) in spans.items() if n > 1}
            i = 0
            for cell in tr.xpath("./td|./th"):
                while i in row:
                    i += 1
                width, height = (
                    min(40, max(1, int(cell.get(a) or 1)))
                    for a in ("colspan", "rowspan")
                )
                val = text(cell)
                for col in range(i, i + width):
                    row[col] = val
                    if height > 1:
                        spans[col] = (height - 1, val)
                i += width
            if row:
                rows.append([row.get(j, "") for j in range(max(row) + 1)])
        if rows:
            yield rows[0], rows[1:]


def date(s):
    try:
        return datetime.strptime(s, "%d %B %Y").date()
    except ValueError:
        return None


def league(doc, teams, today):
    out = {}
    for header, rows in tables(doc):
        if header[:3] == ["Clube", "Antecessor", "Data"] and "Sucessor" in header:
            for row in rows:
                t = resolve(row[0], teams)
                fields = dict(zip(header, row))
                successor = fields.get("Sucessor", "")
                change = fields.get("Data", "")
                if (
                    t
                    and t in out
                    and 2 <= len(successor) <= 70
                    and re.fullmatch(r"\d{1,2}(?:º|°)? de [a-zç]+", change)
                ):
                    out[t]["change"] = dict(
                        before=row[1], after=successor, when=change + " de 2026"
                    )
            continue
        if header[0] not in ("Team", "Equipe"):
            continue
        for row in rows:
            team = resolve(row[0], teams)
            if not team:
                continue
            fields = dict(zip(header, row))
            for label, name in [
                ("Stadium", "ground"),
                ("Estádio (mando)", "ground"),
                ("Manager", "coach"),
                ("Captain", "captain"),
            ]:
                v = fields.get(label, "")
                if 2 <= len(v) <= 75 and not re.search(
                    r"[<>{}]|vacant|unknown|TBD", v, re.I
                ):
                    out.setdefault(team, {})[name] = v
            appointed = date(fields.get("Date of appointment", ""))
            if (
                appointed
                and appointed <= today
                and fields.get("Incoming manager")
                and fields["Incoming manager"] == out.get(team, {}).get("coach")
            ):
                out[team]["appointed"] = appointed.isoformat()
    if sum("ground" in r for r in out.values()) < 16:
        raise ValueError("Tabela incompleta")
    return out


def story(team, kind, source, when, detail, player=None):
    return dict(
        team=team,
        type=kind,
        source=source,
        date=when.isoformat(),
        detail=detail,
        player=player,
        status="Contexto",
        stale=False,
    )


def injuries(doc, team, url, today):
    for header, rows in tables(doc):
        if not {"Name", "Inj. Date", "Ret. Date", "Source"}.issubset(header):
            continue
        out = {}
        for row in rows:
            fields = dict(zip(header, row))
            onset = date(fields.get("Inj. Date", ""))
            player = fields.get("Name", "")
            if (
                not onset
                or not 0 <= (today - onset).days <= 30
                or not 2 <= len(player) <= 50
                or not fields.get("Source")
                or "Ret. Date" not in fields
            ):
                continue
            if not fields["Ret. Date"] and (
                player not in out or out[player]["date"] < onset.isoformat()
            ):
                out[player] = story(
                    team,
                    "Lesão registrada",
                    url,
                    onset,
                    "Sem retorno informado na tabela. Não confirma ausência na próxima partida.",
                    player,
                )
        return list(out.values())
    raise ValueError("Sem tabela de lesões")


def club(doc, team, url, today):
    out = {}
    months = "janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro".split()
    seen = 0
    for a in doc.xpath("//a[@href]"):
        href = a.get("href")
        link = urljoin(url, href)
        if (
            not valid_url(link)
            or urlsplit(link).netloc != urlsplit(url).netloc
            or not re.match(
                r"^/(?:noticias/(?:futebol|masculino)|noticia)/[a-z0-9-]+/?$",
                urlsplit(link).path,
            )
        ):
            continue
        title = text(a)
        if not title:
            continue
        found = re.search(r"\b(\d\d)/(\d\d)/(\d{4}|\d\d)\b", title)
        try:
            if found:
                d, m, y = map(int, found.groups())
                when = datetime(2000 + y if y < 100 else y, m, d).date()
            elif team == "Fluminense":
                d, m, y = norm(
                    text(a.xpath('../preceding-sibling::span[@class="data"][1]')[0])
                ).split(" de ")
                when = datetime(int(y), months.index(m) + 1, int(d)).date()
            else:
                continue
        except (IndexError, ValueError):
            continue
        seen += 1
        t = norm(title)
        if not 0 <= (today - when).days <= 7 or re.search(
            EXCLUDE + r"|xerem|futsal|volei|basquete|sub [0-9]|feminino", t
        ):
            continue
        kind = next(
            (k for k, pat in TOPICS.items() if re.search(r"\b(?:" + pat + r")\b", t)),
            None,
        )
        if "novo tecnico" in t or "comissao tecnica" in t:
            kind = "Mudança técnica"
        if not kind:
            kind = "Notícia do clube"
        if kind not in out or out[kind]["date"] < when.isoformat():
            out[kind] = story(
                team,
                kind,
                link,
                when,
                "Publicação oficial do clube. Consulte o comunicado.",
            )
    if not seen:
        raise ValueError("Formato não reconhecido")
    return list(out.values())


def parse(code, raw, teams, now):
    name, url = SOURCES[code]
    doc = html.fromstring(raw)
    for node in doc.xpath("//script|//style|//sup|//noscript"):
        node.drop_tree()
    today = now.astimezone(SP).date()
    if code.startswith("w"):
        return league(doc, teams.get(name, []), today)
    if code == "FC_Barcelona":
        return injuries(doc, name, url, today)
    return club(doc, name, url, today)


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def batch(previous, teams, local=False):
    now = datetime.now(UTC)
    result = {}
    for code, (name, url) in SOURCES.items():
        if (
            now.astimezone(SP).date().isoformat()
            >= ("2027-01-01" if code in ("wbr", "wbb") else "2027-07-01")
            and "wikipedia.org" in url
        ):
            continue
        old = previous.get(code, {})
        age = now - datetime.fromisoformat(old["at"]) if old else timedelta.max
        if (
            old
            and old.get("url") == url
            and timedelta() <= age < timedelta(hours=6)
            and not (
                local
                and os.getenv("GITHUB_EVENT_NAME") in ("push", "workflow_dispatch")
            )
            and not old.get("stale")
        ):
            result[code] = old
            continue
        try:
            if code.startswith("w"):
                time.sleep(1)
            raw = get(url, local)
            at = datetime.now(UTC)
            rows = parse(code, raw, teams, at)
            if code.startswith("w") and len(rows) < len(old.get("rows", {})):
                raise ValueError("Cobertura reduzida")
            result[code] = dict(
                url=url,
                at=at.isoformat(),
                via="Firecrawl" if local else "HTML",
                rows=rows,
                stale=False,
            )
            print(code, result[code]["via"], len(rows), flush=True)
        except Exception as exc:
            print(
                code,
                "coleta indisponível",
                type(exc).__name__,
                getattr(exc, "code", ""),
                flush=True,
            )
            if local and getattr(exc, "code", 0) in (400, 401, 422):
                print(
                    re.sub(
                        "[^A-Za-z0-9 .,_:-]", " ", exc.read(360).decode(errors="ignore")
                    ),
                    flush=True,
                )
                break
            if (
                not local
                and old
                and old.get("url") == url
                and timedelta() <= age < timedelta(days=1)
            ):
                result[code] = dict(old, stale=True)
    return result


def teams_from(matches):
    teams = {}
    for m in matches:
        if m["date"] >= "2026-01-01":
            teams.setdefault(m["league"], set()).update((m["home"], m["away"]))
    return teams


def enrich(matches, events, refresh):
    cache = load(CACHE)
    if refresh:
        # A etapa isolada entrega somente fatos estruturados.
        partial = load(Path(".cache/collected/web.json"))
        cache.update(
            {
                k: v
                for k, v in partial.items()
                if k in SOURCES and v.get("url") == SOURCES[k][1]
            }
        )
        cache = batch(cache, teams_from(matches))
        CACHE.write_text(
            json.dumps(cache, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        )
    profiles = {}
    sources = []
    for code, item in cache.items():
        info = {k: item[k] for k in ("at", "url", "via", "stale")}
        sources.append(dict(info, count=len(item["rows"])))
        if code.startswith("w"):
            profiles.update(
                {name: dict(row, **info) for name, row in item["rows"].items()}
            )
        else:
            for e in item["rows"]:
                current = events.setdefault(e["team"], [])
                if not any(
                    (x["source"], x.get("player")) == (e["source"], e["player"])
                    for x in current
                ):
                    current.append(
                        dict(
                            e,
                            collectedAt=item["at"],
                            stale=item["stale"],
                            via=item["via"],
                        )
                    )
    return dict(profiles=profiles, sources=sources)


if __name__ == "__main__":
    target = Path(".cache/collected/web.json")
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(
        json.dumps(
            batch(
                load(CACHE), teams_from(load(Path("public/data.json"))["matches"]), True
            ),
            ensure_ascii=False,
        )
    )
