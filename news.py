"""Índice de links recentes de clubes brasileiros. Não republica matérias."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
from urllib.parse import urlsplit
from urllib.request import Request, build_opener
from xml.etree import ElementTree

from context_feed import NoRedirect, valid_url, norm, stamp, TTL, MAX_AGE

CLUBS = {
    "Tottenham Hotspur": "https://www.tottenhamhotspur.com/sitemap/news_1.xml",
    "Hull City": "https://www.wearehullcity.co.uk/sitemap.xml",
    "Atlético-MG": "https://atletico.com.br/feed/",
    "São Paulo": "https://www.saopaulofc.net/feed/",
    "Bahia": "https://www.esporteclubebahia.com.br/feed/",
    "Santos": "https://www.santosfc.com.br/feed/",
    "Fortaleza": "https://fortaleza1918.com.br/feed/",
    "Sport": "https://sportrecife.com.br/feed/",
    "Chapecoense": "https://chapecoense.com/feed/",
    "Vitória": "https://ecvitoria.com.br/feed/",
    "Remo": "https://www.remo100porcento.com/feed",
}
ALIASES = {
    "tottenham": "Tottenham Hotspur",
    "hull": "Hull City",
    "atletico mineiro": "Atlético-MG",
    "clube atletico mineiro": "Atlético-MG",
    "sport recife": "Sport",
    "sport club do recife": "Sport",
    "sport pe": "Sport",
    "clube do remo": "Remo",
    "remo pa": "Remo",
    "sao paulo sp": "São Paulo",
    "vitoria ba": "Vitória",
    "santos sp": "Santos",
}
CACHE = Path(".cache/mpnews")
LIMIT = 1200000
TOPICS = {
    "Escalação": r"escalacoes|escalacao|escalad[oa]s?|onze iniciais|time titular",
    "Relacionados": r"relacionados|convocados",
    "Desfalque": r"desfalques?|desfalca|fora do jogo",
    "Lesão": r"lesoes|lesao|lesionad[oa]s?|boletim medico|departamento medico",
    "Suspensão": r"suspensos?|suspensao|cumpre suspensao",
    "Retorno": r"volta aos treinos|retorna aos treinos|recuperado",
    "Elenco": r"renovacao|renovado|contratacao|contrato|reforco|em definitivo|artilheiro",
    "Treino": r"treino|treina|treinamento|preparacao",
    "Comissão técnica": r"comissao tecnica|treinador|comando do futebol|coordenador tecnico",
    "Competição": r"brasileirao|copa do brasil|libertadores|ranking da cbf|temporada 20\d\d",
}
EXCLUDE = r"\b(sub ?\d+|base|categorias de base|feminina?s?|femininos?|copinha|sereias|meninos da vila|paulistao f|masters|futsal|basquete|volei|olimpicos|eleicao|futebol americano|society)\b"


def identify(name):
    key = re.sub(
        r"^(?:ec|sc|fc|ac|esporte clube) | (?:fc|afc|ec|sc|futebol clube|saf)$",
        "",
        norm(name),
    )
    return ALIASES.get(key) or next((club for club in CLUBS if norm(club) == key), None)


def read_feed(raw, team, url, at, now):
    if (
        len(raw) > LIMIT
        or b"<!DOCTYPE" in raw.upper()
        or b"<!ENTITY" in raw.upper()
        or b"\0" in raw
    ):
        raise ValueError("XML inválido")
    root = ElementTree.fromstring(raw)
    if root.tag.endswith("}urlset"):
        return sitemap(root, team, url, at, now)
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("RSS ausente")
    host = urlsplit(url).hostname
    events = {}
    for item in root.findall("./channel/item"):
        try:
            date = stamp(item.findtext("pubDate", ""))
            link = urlsplit((item.findtext("link") or "").strip())
            source = link._replace(query="", fragment="").geturl()
            if not valid_url(source) or link.netloc != host or not link.path.strip("/"):
                continue
            if not now - MAX_AGE <= date <= at <= now:
                continue
            title = norm(item.findtext("title") or "")
            category = norm(" ".join(c.text or "" for c in item.findall("category")))
            if not title or re.search(
                EXCLUDE, title + " " + category + " " + norm(link.path)
            ):
                continue
            themes = [
                kind
                for kind, pattern in TOPICS.items()
                if re.search(rf"\b({pattern})\b", title)
            ]
            if host == "www.santosfc.com.br" and category not in (
                "futebol masculino",
                "futebol profissional",
            ):
                continue
            if not themes and category not in (
                "futebol",
                "futebol profissional",
                "futebol masculino",
            ):
                continue
            topic = themes[0] if themes else "Futebol"
            if re.search(r"\b(nega|nao|descarta|sem|falso|desmente)\b", title):
                topic = "Futebol"
            status = "Não verificado"
            if re.search(r"\b(rumor|boato|especulacao)\b", title):
                status = "Rumor"
            elif topic != "Futebol" and re.search(r"\b(provaveis|provavel)\b", title):
                status = "Provável"
            obj = dict(
                team=team,
                date=date.isoformat(),
                type=topic,
                player=None,
                source=source,
                status=status,
                stale=False,
                collectedAt=at.isoformat(),
                detail=f"{host} · Tema da publicação. Consulte a fonte para conferir a equipe e a partida.",
            )
            if topic not in events or events[topic]["date"] < obj["date"]:
                events[topic] = obj
        except (ValueError, TypeError, OverflowError):
            continue
    return sorted(events.values(), key=lambda x: x["date"], reverse=True)[:6]


def sitemap(root, team, url, at, now):
    host = urlsplit(url).hostname
    out = {}
    for item in root.findall("{*}url"):
        link = item.findtext("{*}loc", "")
        if not valid_url(link) or not link.startswith("https://" + host + "/news/"):
            continue
        pub = item.findtext("{*}news/{*}publication_date")
        if pub:
            date = stamp(pub)
            if not now - MAX_AGE <= date <= at:
                continue
            day = date.isoformat()
        else:
            try:
                date = datetime.strptime(
                    "/".join(urlsplit(link).path.split("/")[2:5]), "%Y/%B/%d"
                ).date()
            except ValueError:
                continue
            if not (now - MAX_AGE).date() <= date <= at.date():
                continue
            day = date.isoformat()
        text = norm(link.split("/news/")[1])
        if re.search(
            r"\b(wsl|women|academy|youth|under \d+s?|u\d+s?|fantasy|tickets|quiz|foundation)\b",
            text,
        ):
            continue
        categories = {
            "Escalação": "line ups?|starting xi|team sheet",
            "Atualizações do elenco": "team news|injury|injuries|suspended",
            "Pré-jogo": "match preview|pre match",
            "Guia da partida": "matchday guide|how to watch",
        }
        topic = next(
            (k for k, v in categories.items() if re.search(rf"\b({v})\b", text)), None
        )
        if topic and (topic not in out or day > out[topic]["date"]):
            out[topic] = dict(
                team=team,
                type=topic,
                source=link,
                player=None,
                date=day,
                status="Não verificado",
                stale=False,
                collectedAt=at.isoformat(),
                detail=f"{host} · Consulte a publicação do clube para verificar os detalhes.",
            )
    return sorted(out.values(), key=lambda x: x["date"], reverse=True)


def fetch(pair):
    team, url = pair
    path = CACHE / (sha256(("v2" + url).encode()).hexdigest() + ".json")
    now = datetime.now(timezone.utc)
    old = []
    try:
        cached = json.loads(path.read_text())
        when = stamp(cached["collectedAt"])
        if 0 <= (now - when).total_seconds() < 86400:
            old = [
                dict(e, team=team)
                for e in cached["events"]
                if str((now - MAX_AGE).date()) <= e["date"][:10] <= str(when.date())
            ]
            if now - when < TTL:
                return team, old
    except (ValueError, KeyError, TypeError, OSError):
        pass
    try:
        req = Request(url, headers={"User-Agent": "MatchPredict/1.1 (RSS reader)"})
        with build_opener(NoRedirect).open(req, timeout=10) as resp:
            raw = resp.read(LIMIT + 1)
        at = datetime.now(timezone.utc)
        events = read_feed(raw, team, url, at, at)
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(collectedAt=at.isoformat(), events=events)))
        tmp.replace(path)
        return team, events
    except Exception:
        print("RSS indisponível:", urlsplit(url).hostname, file=sys.stderr)
        return team, [
            dict(e, stale=True, detail="Cache desatualizado. " + e["detail"])
            for e in old
        ]


def collect(teams):
    """Até uma requisição por domínio. Equipes desconhecidas não disparam requisições."""
    sources = {}
    out = {team: [] for team in teams}
    for team in out:
        club = identify(team)
        if club:
            sources.setdefault(CLUBS[club], team)
    with ThreadPoolExecutor(max_workers=3) as pool:
        out.update(pool.map(fetch, ((team, url) for url, team in sources.items())))
    return out


if __name__ == "__main__":
    for team, events in collect(CLUBS).items():
        print(team, [(item["type"], item["date"]) for item in events])
