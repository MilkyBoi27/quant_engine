"""
collectors/weather.py

Weather data collector.

Collects current weather observations for configured
locations.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class WeatherCollector(BaseCollector):

    name = "weather"

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.config.get("collectors", {}).get("weather", {}).get("api_key")

    # --------------------------------------------------

    @property
    def locations(self):

        return self.config.get("collectors", {}).get("weather", {}).get(

            "locations",

            [

                "London,UK",

                "New York,US",

            ],

        )

    # --------------------------------------------------

    async def fetch(self):

        features = {}

        metadata = {}

        for location in self.locations:

            weather = await self._current_weather(location)

            if weather is None:

                continue

            prefix = (

                location

                .split(",")[0]

                .lower()

                .replace(" ", "_")

            )

            main = weather["main"]

            wind = weather["wind"]

            clouds = weather.get("clouds", {})

            rain = weather.get("rain", {})

            weather_info = weather["weather"][0]

            features.update(

                {

                    f"{prefix}_temp": main["temp"],

                    f"{prefix}_feels_like": main["feels_like"],

                    f"{prefix}_humidity": main["humidity"],

                    f"{prefix}_pressure": main["pressure"],

                    f"{prefix}_wind_speed": wind.get("speed"),

                    f"{prefix}_wind_direction": wind.get("deg"),

                    f"{prefix}_cloud_cover": clouds.get("all"),

                    f"{prefix}_rain_1h": rain.get("1h", 0.0),

                    f"{prefix}_weather":

                        weather_info["main"],

                }

            )

            metadata[prefix] = {

                "country": weather["sys"]["country"],

                "description": weather_info["description"],

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _current_weather(

        self,

        location: str,

    ):

        url = self.BASE_URL

        import urllib.parse

        query_string = urllib.parse.urlencode({

            "q": location,

            "appid": self.api_key,

            "units": "metric",

        })

        full_url = f"{url}?{query_string}"

        response = self.get_json(full_url)

        return response