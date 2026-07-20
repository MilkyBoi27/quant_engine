"""
features/market.py

Market feature engineering.

Generates basic market features from historical
Alpaca collector data.

Author: Milo Norman
"""

from __future__ import annotations

from features.base import BaseFeature


class MarketFeature(BaseFeature):

    name = "market"

    # --------------------------------------------------

    async def transform(self):

        rows = await self.storage.load("alpaca")

        if len(rows) < 2:
            return {}

        latest = rows[0]
        previous = rows[1]

        latest_features = latest[4]
        previous_features = previous[4]

        # SQLite currently stores JSON as TEXT.
        # Your storage layer can later decode this automatically.

        import json

        latest_features = json.loads(latest_features)
        previous_features = json.loads(previous_features)

        features = {}

        for key, value in latest_features.items():

            if not key.endswith("_close"):
                continue

            previous_value = previous_features.get(key)

            if previous_value is None:
                continue

            ticker = key.replace("_close", "")

            if previous_value != 0:

                features[f"{ticker}_return_1"] = (

                    value - previous_value

                ) / previous_value

            features[f"{ticker}_price"] = value

        return features