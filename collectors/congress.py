"""
collectors/congress.py

Congressional trading collector.

Collects recent congressional trading disclosures.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class CongressCollector(BaseCollector):

    name = "congress"

    BASE_URL = "https://api.capitoltrades.com/trades"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.config.get("collectors", {}).get("congress", {}).get("api_key")

    # --------------------------------------------------

    @property
    def page_size(self):

        return self.config.get("collectors", {}).get("congress", {}).get(

            "page_size",

            100,

        )

    # --------------------------------------------------

    async def fetch(self):

        trades = await self._latest_trades()

        features = {

            "congress_trade_count": len(trades),

            "congress_trades": trades,

        }

        metadata = {

            "page_size": self.page_size,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _latest_trades(self):

        import urllib.parse
        params = {
            "page_size": self.page_size,
        }
        query_string = urllib.parse.urlencode(params)
        url = f"{self.BASE_URL}?{query_string}"

        headers = {
            "Authorization": f"Token {self.api_key}",
        }

        response = self.get_json(url, headers=headers)

        payload = response

        trades = []

        for trade in payload.get("results", []):

            politician = trade.get("politician", {})

            issuer = trade.get("issuer", {})

            asset = trade.get("asset", {})

            trades.append(

                {

                    "politician": politician.get("name"),

                    "party": politician.get("party"),

                    "state": politician.get("state"),

                    "issuer": issuer.get("name"),

                    "ticker": asset.get("ticker"),

                    "asset_type": asset.get("asset_type"),

                    "transaction": trade.get("tx_type"),

                    "amount": trade.get("amount"),

                    "trade_date": trade.get("transaction_date"),

                    "disclosure_date": trade.get("disclosure_date"),

                }

            )

        return trades