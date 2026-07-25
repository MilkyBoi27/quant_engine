"""
collectors/earnings.py

Corporate earnings calendar collector.

Collects upcoming earnings announcements.

Author: Milo Norman
"""

from __future__ import annotations

from datetime import date, timedelta

import urllib.parse

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class EarningsCollector(BaseCollector):

    name = "earnings"

    BASE_URL = "https://financialmodelingprep.com/api/v3"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.config.get("collectors", {}).get("earnings", {}).get("api_key", "")

    # --------------------------------------------------

    @property
    def days_ahead(self):

        return self.config.get("collectors", {}).get(

            "earnings", {}

        ).get(

            "days_ahead",

            7,

        )

    # --------------------------------------------------

    async def fetch(self):

        earnings = await self._calendar()

        features = {

            "earnings_count": len(earnings),

            "earnings": earnings,

        }

        metadata = {

            "window_days": self.days_ahead,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _calendar(self):

        start = date.today()

        end = start + timedelta(days=self.days_ahead)

        params = {

            "from": start.isoformat(),

            "to": end.isoformat(),

            "apikey": self.api_key,

        }

        url = f"{self.BASE_URL}/earning_calendar?{urllib.parse.urlencode(params)}"

        payload = self.get_json(url)

        earnings = []

        for event in payload:

            earnings.append(

                {

                    "symbol": event.get("symbol"),

                    "company": event.get("company"),

                    "date": event.get("date"),

                    "time": event.get("time"),

                    "eps_estimate": event.get("epsEstimated"),

                    "revenue_estimate": event.get("revenueEstimated"),

                    "fiscal_date": event.get("fiscalDateEnding"),

                }

            )

        return earnings