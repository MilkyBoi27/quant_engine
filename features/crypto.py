"""
features/crypto.py

Cryptocurrency feature engineering.

Generates crypto-related features from stored
CoinGecko collector data.

Author: Milo Norman
"""

from __future__ import annotations

import json

from features.base import BaseFeature


class CryptoFeature(BaseFeature):

    name = "crypto"

    # --------------------------------------------------

    async def transform(self):

        rows = await self.storage.load("crypto")

        if not rows:

            return {}

        latest = json.loads(rows[0][4])

        features = {}

        # --------------------------------------------------
        # Copy numeric values
        # --------------------------------------------------

        for key, value in latest.items():

            if isinstance(

                value,

                (int, float),

            ):

                features[key] = value

        # --------------------------------------------------
        # Derived features
        # --------------------------------------------------

        btc_price = latest.get(

            "bitcoin_price"

        )

        eth_price = latest.get(

            "ethereum_price"

        )

        btc_market_cap = latest.get(

            "bitcoin_market_cap"

        )

        eth_market_cap = latest.get(

            "ethereum_market_cap"

        )

        if (

            btc_price is not None

            and

            eth_price not in (None, 0)

        ):

            features["btc_eth_price_ratio"] = (

                btc_price

                /

                eth_price

            )

        if (

            btc_market_cap is not None

            and

            eth_market_cap not in (None, 0)

        ):

            features["btc_eth_market_cap_ratio"] = (

                btc_market_cap

                /

                eth_market_cap

            )

        return features