"""
collectors/alpaca.py

Alpaca Market Data collector.

Collects OHLCV market data for configured symbols.

Author: Milo Norman
"""

from __future__ import annotations

from datetime import datetime

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class AlpacaCollector(BaseCollector):

    name = "alpaca"

    BASE_URL = "https://data.alpaca.markets/v2"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.config.get("collectors", {}).get("alpaca", {}).get("api_key")

    # --------------------------------------------------

    @property
    def secret_key(self):

        return self.config.get("collectors", {}).get("alpaca", {}).get("secret_key")

    # --------------------------------------------------

    @property
    def symbols(self):

        return self.config.get("collectors", {}).get("alpaca", {}).get(

            "symbols",

            ["SPY"],

        )

    # --------------------------------------------------

    @property
    def timeframe(self):

        return self.config.get("collectors", {}).get("alpaca", {}).get(

            "timeframe",

            "1Min",

        )

    # --------------------------------------------------

    def default_headers(self):

        return {

            "APCA-API-KEY-ID": self.api_key,

            "APCA-API-SECRET-KEY": self.secret_key,

            "User-Agent": "QuantEngine/1.0",

        }

    # --------------------------------------------------

    async def fetch(self):

        features = {}

        metadata = {}

        for symbol in self.symbols:

            bars = await self._latest_bar(symbol)

            if bars is None:

                continue

            prefix = symbol.lower()

            features.update(

                {

                    f"{prefix}_open": bars["o"],

                    f"{prefix}_high": bars["h"],

                    f"{prefix}_low": bars["l"],

                    f"{prefix}_close": bars["c"],

                    f"{prefix}_volume": bars["v"],

                    f"{prefix}_trade_count": bars.get("n"),

                    f"{prefix}_vwap": bars.get("vw"),

                }

            )

            metadata[symbol] = {

                "timestamp": bars["t"],

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _latest_bar(

        self,

        symbol: str,

    ):

        endpoint = (

            f"{self.BASE_URL}"

            f"/stocks/{symbol}/bars/latest"

        )

        response = self.get_json(

            endpoint,

            headers=self.default_headers()

        )

        return response.get("bar")