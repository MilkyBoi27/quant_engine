"""
collectors/fred.py

Federal Reserve Economic Data (FRED) collector.
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class FredCollector(BaseCollector):

    name = "fred"

    BASE_URL = "https://api.stlouisfed.org/fred"

    @property
    def api_key(self):
        return self.config.get(
            "collectors",
            {}
        ).get(
            "fred",
            {}
        ).get(
            "api_key"
        )

    @property
    def series(self):
        return self.config.get(
            "collectors",
            {}
        ).get(
            "fred",
            {}
        ).get(
            "series",
            {
                "fed_funds_rate": "FEDFUNDS",
                "cpi": "CPIAUCSL",
                "unemployment": "UNRATE",
                "gdp": "GDP",
            },
        )

    async def fetch(self):

        if not self.api_key:
            raise RuntimeError("Missing FRED_API_KEY")

        features = {}
        metadata = {}

        for feature_name, series_id in self.series.items():

            observation = await self._latest_observation(series_id)

            if observation is None:
                continue

            value = observation.get("value")

            if value in (None, "."):
                continue

            try:
                value = float(value)
            except (TypeError, ValueError):
                continue

            features[feature_name] = value

            metadata[feature_name] = {
                "series": series_id,
                "date": observation.get("date"),
            }

        return CollectorResult.ok(
            source=self.name,
            features=features,
            metadata=metadata,
        )

    async def _latest_observation(self, series_id):

        response = self.get_json(
            f"{self.BASE_URL}/series/observations",
            params={
                "series_id": series_id,
                "api_key": self.api_key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": 1,
            },
        )

        observations = response.get("observations", [])

        if not observations:
            return None

        return observations[0]