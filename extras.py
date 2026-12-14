"""Dados opcionais por partida. Nunca altera os modelos ou o histórico."""

import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, build_opener
from zoneinfo import ZoneInfo

from context_feed import NoRedirect, norm, stamp

SP = ZoneInfo("America/Sao_Paulo")
SOURCE = "https://www.api-football.com/documentation_v3"
LIMIT = 8_000_000


class Client:
    def __init__(self, key):
        self.key = key
        self.remaining = 10
        self.opener = build_opener(NoRedirect())

    def get(self, endpoint, **query):
        if self.remaining <= 0:
            return []
        if self.remaining < 10:
            time.sleep(1)
        self.remaining -= 1
        url = "https://v3.football.api-sports.io/" + endpoint + "?" + urlencode(query)
        req = Request(url, headers={"x-apisports-key": self.key})
        with self.opener.open(req, timeout=12) as resp:
            for header in ("x-ratelimit-requests-remaining", "x-ratelimit-remaining"):
                if resp.headers.get(header):
                    self.remaining = min(self.remaining, int(resp.headers[header]))
            payload = json.loads(resp.read(LIMIT + 1))
        if payload.get("errors") or not isinstance(payload.get("response"), list):
            raise ValueError("Cobertura indisponível")
        return payload["response"]


def club(name):
    key = re.sub(
        r"^(?:fc|afc|sc|ec|cr|se|ac|cf) | (?:fc|afc|ec|cf|sc)$", "", norm(name)
    )
    return {
        "atletico mineiro": "atletico mg",
        "athletico paranaense": "athletico pr",
        "tottenham hotspur": "tottenham",
        "wolverhampton wanderers": "wolves",
        "newcastle united": "newcastle",
        "brighton hove albion": "brighton",
    }.get(key, key)


def join(matches, fixtures):
    index = defaultdict(list)
    for f in fixtures:
        teams = f["teams"]
        kickoff = stamp(f["fixture"]["date"])
        pair = tuple(club(teams[side]["name"]) for side in ("home", "away"))
        if (
            all(pair)
            and pair[0] != pair[1]
            and f["fixture"]["status"]["short"] not in ("PST", "CANC", "ABD", "TBD")
        ):
            index[kickoff, pair].append(f)
    for m in matches:
        pair = (club(m["home"]), club(m["away"]))
        found = index[stamp(m["kickoff"]), pair]
        if len(found) == 1:
            yield m, found[0]


def details(m, fixture, injuries, lineups, now):
    fid = fixture["fixture"]["id"]
    teams = {fixture["teams"][s]["id"]: m[s] for s in ("home", "away")}
    output = defaultdict(list)
    starters = set()
    reported = set()

    def add(team, kind, status, detail, player=None):
        output[team].append(
            dict(
                team=team,
                type=kind,
                player=player,
                status=status,
                source=SOURCE,
                fixtureId=fid,
                detail=detail,
                date=now.isoformat(),
                collectedAt=now.isoformat(),
                stale=False,
            )
        )

    for item in lineups:
        team = teams.get(item["team"]["id"])
        players = [v["player"] for v in item.get("startXI") or []]
        names = [p["name"].strip() for p in players if p.get("name")]
        ids = {p.get("id") for p in players}
        if (
            team
            and len(names) == 11
            and all(names)
            and len(ids) == 11
            and None not in ids
            and not output[team]
        ):
            starters.update(ids)
            add(
                team,
                "Escalação",
                "Confirmado",
                "Titulares segundo API-Football — " + ", ".join(names),
            )
    for item in injuries:
        if item["fixture"]["id"] != fid:
            continue
        team = teams.get(item["team"]["id"])
        player = item["player"]
        pid = player.get("id")
        if (
            not team
            or not pid
            or pid in starters
            or pid in reported
            or not player.get("name")
        ):
            continue
        reason = norm(player.get("reason") or "")
        if player["type"] == "Missing Fixture":
            kind = (
                "Suspensão"
                if reason in ("suspended", "suspension", "red card", "yellow cards")
                else "Desfalque"
            )
            add(
                team,
                kind,
                "Confirmado",
                "Ausência informada pela API-Football.",
                player["name"],
            )
        elif player["type"] == "Questionable":
            add(
                team,
                "Disponibilidade",
                "Não verificado",
                "Participação em dúvida segundo API-Football.",
                player["name"],
            )
        else:
            continue
        reported.add(pid)
    return dict(output)


def collect(matches):
    key = os.getenv("API_FOOTBALL_KEY")
    if not key or os.getenv("API_FOOTBALL_PUBLISH") != "yes":
        return {}
    now = datetime.now(timezone.utc)
    today = now.astimezone(SP).date()
    client = Client(key)
    found = {}
    try:
        current = [
            m
            for m in matches
            if m.get("kind") != "backtest"
            and m.get("kickoff")
            and stamp(m["kickoff"]).astimezone(SP).date() == today
        ]
        if not current:
            return {}
        params = dict(date=str(today), timezone=str(SP))
        pairs = list(join(current, client.get("fixtures", **params)))
        if not pairs:
            return {}
        try:
            injuries = client.get("injuries", **params)
        except (ValueError, OSError):
            injuries = []
            print("API-Football sem dados de ausências.", file=sys.stderr)
        pairs.sort(
            key=lambda pair: abs((stamp(pair[0]["kickoff"]) - now).total_seconds())
        )
        for m, f in pairs:
            seconds = (stamp(m["kickoff"]) - now).total_seconds()
            lineup = []
            if seconds <= 45 * 60:
                try:
                    lineup = client.get("fixtures/lineups", fixture=f["fixture"]["id"])
                except (ValueError, OSError):
                    print("API-Football sem escalação.", file=sys.stderr)
                    client.remaining = 0
            events = details(m, f, injuries, lineup, datetime.now(timezone.utc))
            if events:
                found[m["id"]] = events
    except (ValueError, OSError, TypeError, KeyError, AttributeError, OverflowError):
        print("API-Football indisponível ou resposta inválida.", file=sys.stderr)
    return found
