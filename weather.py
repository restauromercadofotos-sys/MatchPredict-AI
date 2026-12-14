"""Previsão para a região da cidade do mandante. Sem efeitos nos modelos."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
import json
import math
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SOURCE = "https://api.open-meteo.com/v1/forecast"
CACHE = Path("data/weather/forecast.json")
HORIZON = timedelta(days=7)
TTL = timedelta(hours=3)
VARIABLES = ["temperature_2m", "precipitation_probability", "wind_speed_10m"]

# Região da cidade ou metrópole associada ao mandante. Estádios podem mudar.
CITIES = {}
for line in """Curitiba|-25.43|-49.27|Athletico Paranaense|Coritiba
Belo Horizonte|-19.92|-43.94|Atlético Mineiro|Cruzeiro|América Mineiro
Salvador|-12.97|-38.5|Bahia|Vitória
Rio de Janeiro|-22.91|-43.18|Botafogo|Flamengo|Fluminense|Vasco da Gama
Bragança Paulista|-22.95|-46.54|Bragantino
Chapecó|-27.10|-52.62|Chapecoense
São Paulo|-23.55|-46.63|Corinthians|Palmeiras|São Paulo
Porto Alegre|-30.03|-51.23|Grêmio|Internacional
Mirassol|-20.82|-49.52|Mirassol
Belém|-1.46|-48.5|Remo
Santos|-23.96|-46.33|Santos
São João del-Rei|-21.14|-44.26|Athletic
Goiânia|-16.68|-49.25|Atlético Goianiense|Goiás|Vila Nova
Florianópolis|-27.60|-48.55|Avaí
Ribeirão Preto|-21.18|-47.81|Botafogo-SP
Maceió|-9.66|-35.74|CRB
Fortaleza|-3.72|-38.53|Ceará|Fortaleza
Criciúma|-28.68|-49.37|Criciúma
Cuiabá|-15.60|-56.10|Cuiabá
Caxias do Sul|-29.17|-51.18|Juventude
Londrina|-23.31|-51.16|Londrina
Novo Horizonte|-21.47|-49.22|Novorizontino
Recife|-8.06|-34.88|Náutico|Sport Recife
Ponta Grossa|-25.10|-50.16|Operário Ferroviário
Campinas|-22.91|-47.06|Ponte Preta
São Bernardo do Campo|-23.69|-46.56|São Bernardo
Bilbao|43.26|-2.93|Athletic Club
Pamplona|42.82|-1.64|CA Osasuna
Madri|40.42|-3.70|Club Atlético de Madrid|Real Madrid CF|Rayo Vallecano de Madrid
Vitoria-Gasteiz|42.85|-2.67|Deportivo Alavés
Elche|38.27|-0.70|Elche CF
Barcelona|41.39|2.17|FC Barcelona|RCD Espanyol de Barcelona
Getafe|40.31|-3.73|Getafe CF
Valência|39.47|-0.38|Levante UD|Valencia CF
Málaga|36.72|-4.42|Málaga CF
Vigo|42.24|-8.72|RC Celta de Vigo
A Coruña|43.36|-8.41|RC Deportivo La Coruña
Sevilha|37.39|-5.99|Real Betis Balompié|Sevilla FC
Santander|43.46|-3.81|Real Racing Club de Santander
San Sebastián|43.32|-1.98|Real Sociedad de Fútbol
Villarreal|39.94|-0.10|Villarreal CF
Bournemouth|50.72|-1.88|AFC Bournemouth
Londres|51.51|-0.13|Arsenal FC|Brentford FC|Chelsea FC|Crystal Palace FC|Fulham FC|Tottenham Hotspur FC
Birmingham|52.48|-1.90|Aston Villa FC
Brighton|50.83|-0.14|Brighton & Hove Albion FC
Coventry|52.41|-1.51|Coventry City FC
Liverpool|53.41|-2.98|Liverpool FC|Everton FC
Hull|53.74|-0.34|Hull City AFC
Ipswich|52.06|1.16|Ipswich Town FC
Leeds|53.80|-1.55|Leeds United FC
Manchester|53.48|-2.24|Manchester City FC|Manchester United FC
Newcastle upon Tyne|54.98|-1.62|Newcastle United FC
Nottingham|52.95|-1.15|Nottingham Forest FC
Sunderland|54.91|-1.38|Sunderland AFC
Milão|45.46|9.19|AC Milan|FC Internazionale Milano
Monza|45.58|9.27|AC Monza
Florença|43.77|11.25|ACF Fiorentina
Roma|41.90|12.50|AS Roma|SS Lazio
Bérgamo|45.70|9.67|Atalanta BC
Bolonha|44.49|11.34|Bologna FC 1909
Cagliari|39.22|9.12|Cagliari Calcio
Como|45.81|9.09|Como 1907
Frosinone|41.64|13.35|Frosinone Calcio
Gênova|44.41|8.93|Genoa CFC
Turim|45.07|7.69|Juventus FC|Torino FC
Parma|44.80|10.33|Parma Calcio 1913
Nápoles|40.85|14.27|SSC Napoli
Lecce|40.35|18.17|US Lecce
Sassuolo|44.54|10.78|US Sassuolo Calcio
Udine|46.06|13.24|Udinese Calcio
Veneza|45.44|12.33|Venezia FC
Colônia|50.94|6.96|1. FC Köln
Berlim|52.52|13.40|1. FC Union Berlin
Mainz|50.00|8.27|1. FSV Mainz 05
Leverkusen|51.03|6.98|Bayer 04 Leverkusen
Dortmund|51.51|7.47|Borussia Dortmund
Mönchengladbach|51.18|6.44|Borussia Mönchengladbach
Frankfurt|50.11|8.68|Eintracht Frankfurt
Augsburg|48.37|10.90|FC Augsburg
Munique|48.14|11.57|FC Bayern München
Gelsenkirchen|51.52|7.09|FC Schalke 04
Hamburgo|53.55|9.99|Hamburger SV
Leipzig|51.34|12.37|RB Leipzig
Freiburg|47.99|7.85|SC Freiburg
Paderborn|51.72|8.75|SC Paderborn 07
Spiesen-Elversberg|49.32|7.13|SV 07 Elversberg
Bremen|53.08|8.80|SV Werder Bremen
Sinsheim|49.25|8.88|TSG 1899 Hoffenheim
Stuttgart|48.78|9.18|VfB Stuttgart""".splitlines():
    city, lat, lon, *teams = line.split("|")
    for team in teams:
        CITIES[team] = (city, float(lat), float(lon))


def fetch(places):
    query = urlencode(
        dict(
            latitude=",".join(str(p[1]) for p in places),
            longitude=",".join(str(p[2]) for p in places),
            hourly=",".join(VARIABLES),
            forecast_days=8,
            timezone="GMT",
        ),
        safe=",",
    )
    with urlopen(
        Request(
            SOURCE + "?" + query,
            headers={
                "User-Agent": "MatchPredict-AI/2 (+https://github.com/restauromercadofotos-sys/MatchPredict-AI)"
            },
        ),
        timeout=12,
    ) as resp:
        rows = json.loads(resp.read(1800000))
    if isinstance(rows, dict):
        rows = [rows]
    if len(rows) != len(places):
        raise ValueError("Lote incompleto")
    return dict(zip(places, rows))


def read(row, place, hour, at):
    city, lat, lon = place
    if (
        row["utc_offset_seconds"] != 0
        or abs(row["latitude"] - lat) > 0.3
        or abs(row["longitude"] - lon) > 0.3
    ):
        return None
    if [row["hourly_units"][k] for k in VARIABLES] != ["°C", "%", "km/h"]:
        return None
    hourly = row["hourly"]
    index = hourly["time"].index(hour.strftime("%Y-%m-%dT%H:%M"))
    t, r, w = [hourly[k][index] for k in VARIABLES]
    if not all(type(x) in (float, int) and math.isfinite(x) for x in (t, r, w)):
        return None
    if not (-90 <= t <= 65 and 0 <= r <= 100 and 0 <= w <= 450):
        return None
    return dict(
        city=city,
        temp=t,
        rain=r,
        wind=w,
        collectedAt=at.isoformat(),
        hour=hour.isoformat(),
    )


def enrich(matches, now, refresh):
    now = now.astimezone(UTC)
    cache = {}
    try:
        old = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        old = {}
    missing = {}
    for m in matches:
        m.pop("weather", None)
        place = CITIES.get(m["home"])
        if (
            not place
            or m.get("kind") != "live"
            or not m.get("kickoff")
            or m.get("result")
        ):
            continue
        start = datetime.fromisoformat(m["kickoff"]).astimezone(UTC)
        if not now < start <= now + HORIZON:
            continue
        hour = (start + timedelta(minutes=30)).replace(
            minute=0, second=0, microsecond=0
        )
        key = m["id"] + "|" + start.isoformat()
        if (
            key in old
            and old[key]["city"] == place[0]
            and timedelta()
            <= now - datetime.fromisoformat(old[key]["collectedAt"])
            < TTL
        ):
            m["weather"] = cache[key] = old[key]
        elif refresh:
            missing.setdefault(place, []).append((m, key, hour))
    places = sorted(missing)
    for i in range(0, len(places), 25):
        try:
            rows = fetch(places[i : i + 25])
        except (ValueError, OSError, TypeError):
            print("Open-Meteo indisponível para um lote de cidades")
            continue
        at = datetime.now(UTC)
        for place, row in rows.items():
            for m, key, hour in missing[place]:
                try:
                    item = read(row, place, hour, at)
                    if item and at < datetime.fromisoformat(m["kickoff"]):
                        m["weather"] = cache[key] = item
                except (ValueError, TypeError, IndexError, KeyError):
                    continue
    if refresh and cache:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache, sort_keys=True, ensure_ascii=False))
        tmp.replace(CACHE)
