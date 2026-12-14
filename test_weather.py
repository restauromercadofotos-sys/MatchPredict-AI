import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import weather


class TestWeather(unittest.TestCase):
    def test_missing_hour_invalid_location_and_units(self):
        now = datetime.now(UTC).replace(microsecond=0, second=0, minute=0)
        loc = weather.CITIES["Corinthians"]
        row = dict(
            utc_offset_seconds=0,
            latitude=loc[1],
            longitude=loc[2],
            hourly_units=dict(zip(weather.VARIABLES, ["°C", "%", "km/h"])),
            hourly=dict(
                time=[now.strftime("%Y-%m-%dT%H:%M")],
                temperature_2m=[20],
                precipitation_probability=[0],
                wind_speed_10m=[10],
            ),
        )
        self.assertEqual(weather.read(row, loc, now, now)["rain"], 0)
        self.assertIsNone(weather.read(row, weather.CITIES["Flamengo"], now, now))
        self.assertIsNone(
            weather.read(dict(row, utc_offset_seconds=-10800), loc, now, now)
        )
        row["hourly"]["temperature_2m"] = [None]
        self.assertIsNone(weather.read(row, loc, now, now))
        row["hourly_units"]["wind_speed_10m"] = "mph"
        self.assertIsNone(weather.read(row, loc, now, now))

    def test_eligibility_and_cache(self):
        now = datetime.now(UTC)
        kickoff = (now + timedelta(days=1)).replace(minute=45)
        m = dict(id="a", home="Arsenal FC", kind="live", kickoff=kickoff.isoformat())
        matches = [
            m,
            dict(m, kind="backtest"),
            dict(m, home="Clube novo"),
            dict(m, kickoff=now.isoformat()),
            dict(m, kickoff=(now + timedelta(days=8)).isoformat()),
        ]
        place = weather.CITIES["Arsenal FC"]
        with TemporaryDirectory() as temp, patch.object(
            weather, "CACHE", Path(temp) / "f.json"
        ), patch.object(
            weather, "fetch", return_value={place: {}}
        ) as fetch, patch.object(
            weather, "read"
        ) as read:
            read.return_value = dict(city=place[0], collectedAt=now.isoformat())
            weather.enrich(matches, now, True)
            self.assertEqual(
                read.call_args.args[2],
                (kickoff + timedelta(hours=1)).replace(
                    minute=0, second=0, microsecond=0
                ),
            )
            self.assertEqual(
                ["weather" in x for x in matches], [True, False, False, False, False]
            )
            weather.enrich([m], now, True)
            fetch.assert_called_once()
            weather.enrich([m], now + timedelta(hours=4), False)
            self.assertNotIn("weather", m)
            fetch.side_effect = OSError()
            weather.enrich([m], now + timedelta(hours=4), True)
            self.assertNotIn("weather", m)
