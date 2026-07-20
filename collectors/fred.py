"""
collectors/fred.py

Federal Reserve Economic Data (FRED) collector.

Collects the latest observations for configured
economic indicators.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.result import CollectorResult


class FredCollector(BaseCollector):

    name = "fred"

    BASE_URL = "https://api.stlouisfed.org/fred"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.collector_config["api_key"]

    # --------------------------------------------------

    @property
    def series(self):

        return self.collector_config.get(

            "series",

            {

                "fed_funds_rate": "FEDFUNDS",

                "cpi": "CPIAUCSL",

                "unemployment": "UNRATE",

                "gdp": "GDP",

            },

        )

    # --------------------------------------------------

    async def fetch(self):

        features = {}

        metadata = {}

        for feature_name, series_id in self.series.items():

            observation = await self._latest_observation(

                series_id

            )

            if observation is None:

                continue

            try:

                value = float(

                    observation["value"]

                )

            except ValueError:

                continue

            features[feature_name] = value

            metadata[feature_name] = {

                "series": series_id,

                "date": observation["date"],

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _latest_observation(

        self,

        series_id: str,

    ):

        response = await self.client.get(

            f"{self.BASE_URL}/series/observations",

            params={

                "series_id": series_id,

                "api_key": self.api_key,

                "file_type": "json",

                "sort_order": "desc",

                "limit": 1,

            },

        )

        response.raise_for_status()

        payload = response.json()

        observations = payload.get(

            "observations",

            [],

        )

        if not observations:

            return None

        return observations[0]