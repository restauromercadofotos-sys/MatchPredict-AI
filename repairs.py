"""Revisões factuais históricas, aplicadas só em memória. Fontes em REPAIRS.md."""

from collections import defaultdict
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

CHECKED = "2026-12-15T19:13:37+00:00"
ITALY_SOURCE = "https://it.wikipedia.org/wiki/Serie_A_2024-2025"
CBF = "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2025/"
BRAZIL = "Brasileirão Série B"
SP = ZoneInfo("America/Sao_Paulo")

# Confrontos ordenados, tempo regulamentar da rodada 38.
ITALY = [
    ("2025-05-23", "Como 1907", "FC Internazionale Milano", 0, 2),
    ("2025-05-23", "SSC Napoli", "Cagliari Calcio", 2, 0),
    ("2025-05-24", "Bologna FC 1909", "Genoa CFC", 1, 3),
    ("2025-05-24", "AC Milan", "AC Monza", 2, 0),
    ("2025-05-25", "Atalanta BC", "Parma Calcio 1913", 2, 3),
    ("2025-05-25", "Empoli FC", "Hellas Verona FC", 1, 2),
    ("2025-05-25", "SS Lazio", "US Lecce", 0, 1),
    ("2025-05-25", "Torino FC", "AS Roma", 0, 2),
    ("2025-05-25", "Udinese Calcio", "ACF Fiorentina", 2, 3),
    ("2025-05-25", "Venezia FC", "Juventus FC", 2, 3),
]

# Horários de tabela em Brasília. O placar serve apenas para conferir a identidade.
SERIE_B = [
    ("2025-09-16", "Chapecoense", "Athletico Paranaense", 2, 3, "21:35",
     CBF + "451607/chapecoense-x-athletico-paranaense/829946?view=documentos"),
    ("2025-09-21", "Cuiabá", "Chapecoense", 1, 0, "20:30",
     CBF + "551796/cuiaba-saf-x-chapecoense/829954"),
]


def _corrections():
    for day, home, away, h, a in ITALY:
        yield "it.1", ("Serie A", day, home, away), {"h": h, "a": a}, ITALY_SOURCE, {}
    for day, home, away, h, a, clock, source in SERIE_B:
        local = datetime.fromisoformat(day + "T" + clock).replace(tzinfo=SP)
        fields = dict(time=clock, kickoff=local.astimezone(UTC).isoformat())
        yield BRAZIL, (BRAZIL, day, home, away), fields, source, {"h": h, "a": a}


def apply(data):
    """Preencher lacunas inequívocas sem substituir valores do provedor."""
    report = dict(applied=0, verified=0, conflicts=[], missing=[], checkedAt=CHECKED, changes=[])
    index = defaultdict(list)
    for code in ("it.1", BRAZIL):
        for r in data.get(code, []):
            key = tuple(r.get(k) for k in ("league", "date", "home", "away"))
            index[code, key].append(r)
    for code, key, fields, source, checks in _corrections():
        matches = index[code, key]
        label = " | ".join(key)
        if not matches:
            report["missing"].append(label)
            continue
        if len(matches) != 1:
            report["conflicts"].append(label)
            continue
        row = matches[0]
        if any(row.get(k) != v for k, v in checks.items()) or any(
            row.get(k) is not None and row[k] != v for k, v in fields.items()
        ):
            report["conflicts"].append(label)
            continue
        missing = {k: v for k, v in fields.items() if row.get(k) is None}
        if not missing:
            report["verified"] += 1
            continue
        row.update(missing)
        report["applied"] += 1
        report["changes"].append(dict(id=row["id"], fields=missing, source=source))
    return report
