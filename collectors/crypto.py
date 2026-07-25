"""
collectors/crypto.py

Cryptocurrency market collector.

Collects current market statistics for configured
cryptocurrencies using the CoinGecko API.

Author: Milo Norman
"""

from __future__ import annotations

import urllib.parse

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class CryptoCollector(BaseCollector):

    name = "crypto"

    BASE_URL = "https://api.coingecko.com/api/v3"

    # --------------------------------------------------

    @property
    def coins(self):

        return self.config.get("collectors", {}).get(

            "crypto", {}

        ).get(

            "coins",

            [

                "bitcoin",

                "ethereum",

                "solana",

            ],

        )

    # --------------------------------------------------

    @property
    def currency(self):

        return self.config.get("collectors", {}).get(

            "crypto", {}

        ).get(

            "currency",

            "usd",

        )

    # --------------------------------------------------

    async def fetch(self):

        markets = await self._markets()

        features = {}

        metadata = {}

        for coin in markets:

            prefix = coin["id"].lower().replace("-", "_")

            features.update(

                {

                    f"{prefix}_price": coin["current_price"],

                    f"{prefix}_market_cap": coin["market_cap"],

                    f"{prefix}_volume_24h": coin["total_volume"],

                    f"{prefix}_change_24h": coin["price_change_percentage_24h"],

                    f"{prefix}_market_cap_rank": coin["market_cap_rank"],

                    f"{prefix}_circulating_supply": coin["circulating_supply"],

                }

            )

            metadata[prefix] = {

                "symbol": coin["symbol"],

                "last_updated": coin["last_updated"],

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _markets(self):

        params = {

            "vs_currency": self.currency,

            "ids": ",".join(self.coins),

            "order": "market_cap_desc",

            "per_page": len(self.coins),

            "page": 1,

            "sparkline": "false",

        }

        url = f"{self.BASE_URL}/coins/markets?{urllib.parse.urlencode(params)}"

        return self.get_json(url)