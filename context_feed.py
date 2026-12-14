"""Contexto editorial opcional. Não é uma variável do preditor."""

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import time
from unicodedata import normalize
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
from xml.etree import ElementTree

CACHE = Path(".cache/context")
TTL = timedelta(minutes=30)
MAX_AGE = timedelta(days=7)
LIMIT = 1_000_000
RULES = {
    "Suspensão": r"suspensao|suspens[oa]|suspended|suspension",
    "Retorno": r"retorna|volta aos treinos|recuperad[oa]|returns to training|back in training",
    "Lesão": r"lesao|lesionad[oa]|injury|injured",
    "Escalação": r"escalacao|escalad[oa]|starting xi|line[ -]?up",
    "Treinador": r"treinador|tecnico|manager|head coach",
    "Desfalque": r"desfalque|fora do jogo|ruled out",
}
TYPES = {*RULES, "Tática", "Viagem", "Clima", "Rivalidade", "Calendário", "Competição"}
RANK = {"Não verificado": 0, "Rumor": 1, "Provável": 2, "Confirmado": 3}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def clean(s):
    if not isinstance(s, str):
        raise ValueError("texto esperado")
    return " ".join(s.split())


def norm(s):
    return " ".join(
        re.findall(
            r"[a-z0-9]+",
            normalize("NFKD", clean(s).lower()).encode("ascii", "ignore").decode(),
        )
    )


def team_key(s):
    return re.sub(r"^(fc|afc) | (fc|afc)$", "", norm(s))


def valid_url(url):
    parsed = urlsplit(url)
    return (
        parsed.scheme == "https"
        and parsed.hostname
        and "@" not in parsed.netloc
        and not parsed.password
        and not parsed.query
        and not parsed.fragment
        and not re.search(r"[\s\\]", url)
    )


def stamp(s):
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        dt = parsedate_to_datetime(s)
    if not dt.tzinfo:
        raise ValueError("data sem fuso")
    return dt.astimezone(timezone.utc)


def rss_item(item, teams):
    title = clean(item.findtext("title", ""))
    body = norm(title)
    matches = [k for k in teams if k and f" {k} " in f" {body} "]
    if len(matches) != 1 or re.search(r"\b(nao|nega|sem|no|not|denies|false)\b", body):
        return
    types = [k for k, rule in RULES.items() if re.search(rf"\b({rule})\b", body)]
    if len(types) != 1:
        return
    status = "Não verificado"
    if re.search(r"\b(rumou?r|boato|especulacao)\b", body):
        status = "Rumor"
    elif re.search(r"\b(provavel|likely|expected|probable)\b", body):
        status = "Provável"
    # Só aceita nome explícito na forma "[time] | [jogador] | [evento]".
    parts = title.split("|")
    player = None
    if len(parts) == 3 and team_key(parts[0]) == matches[0]:
        player = clean(parts[1])
    return dict(
        team=teams[matches[0]],
        date=item.findtext("pubDate"),
        source=item.findtext("link"),
        player=player,
        status=status,
        type=types[0],
        detail="Tema identificado no título. Consulte a fonte.",
    )


def parse(raw, teams):
    if raw.lstrip().startswith(b"["):
        return json.loads(raw)
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper() or b"\0" in raw:
        raise ValueError("XML não aceito")
    root = ElementTree.fromstring(raw)
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("esperado RSS 2.0 ou lista JSON")
    return [rss_item(i, teams) for i in root.findall("./channel/item")]


def load(url, teams, now):
    if not valid_url(url):
        raise ValueError("URL inválida")
    path = CACHE / (sha256(url.encode()).hexdigest() + ".json")
    old = None
    try:
        obj = json.loads(path.read_text())
        age = now - stamp(obj["at"])
        if timedelta() <= age < timedelta(hours=24):
            old = (parse(obj["data"].encode(), teams), obj["at"], age >= TTL)
            if age < TTL:
                return old
    except (OSError, TypeError, ValueError, KeyError, ElementTree.ParseError):
        pass
    try:
        req = Request(url, headers={"User-Agent": "MatchPredict/1.0"})
        with build_opener(NoRedirect).open(req, timeout=8) as res:
            raw = res.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("resposta excessiva")
        data = raw.decode("utf-8-sig")
        items = parse(data.encode(), teams)
        at = datetime.now(timezone.utc).isoformat()
        CACHE.mkdir(exist_ok=True, parents=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(at=at, data=data)))
        tmp.replace(path)
        return items, at, False
    except (OSError, ValueError, LookupError, ElementTree.ParseError):
        if old:
            return old
        raise


def event(row, teams, now, at, stale):
    if not isinstance(row, dict):
        return
    team = teams.get(team_key(row["team"]))
    when = stamp(row["date"])
    url = clean(row["source"])
    kind = row["type"]
    status = row.get("status", "Não verificado")
    if (
        not team
        or not timedelta() <= now - when <= MAX_AGE
        or when > stamp(at)
        or not valid_url(url)
        or status not in RANK
        or kind not in TYPES
    ):
        return
    player = clean(row.get("player") or "")[:100] or None
    detail = clean(row.get("detail") or "")[:400]
    if stale:
        detail = "Coleta indisponível. Último registro em cache. " + detail
    return dict(
        team=team,
        type=kind,
        status=status,
        date=when.isoformat(),
        collectedAt=at,
        stale=stale,
        player=player,
        source=url,
        detail=detail,
    )


def collect(teams):
    """Um registro por time, tema e jogador em sete dias, com fonte pública."""
    out = {name: [] for name in teams}
    names = {}
    for name in out:
        key = team_key(name)
        if key:
            names[key] = name if key not in names else None
    now = datetime.now(timezone.utc)
    best = {}
    urls = dict.fromkeys(os.getenv("CONTEXT_URLS", "").split())
    for index, url in enumerate(list(urls)[:5]):
        if index:
            time.sleep(1)
        try:
            rows, at, stale = load(url, names, now)
            for row in rows:
                try:
                    e = event(row, names, now, at, stale)
                except (KeyError, TypeError, ValueError, OverflowError):
                    continue
                if e:
                    key = (e["team"], e["type"], norm(e["player"] or ""))
                    score = (not stale, RANK[e["status"]], e["date"])
                    if key not in best or score > best[key][0]:
                        best[key] = (score, e)
        except Exception:
            # Uma fonte opcional nunca interrompe previsões nem expõe o URL no log.
            print(f"Contexto indisponível na fonte {index+1}", file=sys.stderr)
    for _, e in best.values():
        out[e["team"]].append(e)
    return {
        t: sorted(es, key=lambda e: e["date"], reverse=True) for t, es in out.items()
    }
