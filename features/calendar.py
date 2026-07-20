"""
features/calendar.py

Calendar feature engineering.

Generates event-based features from earnings
and congressional trading data.

Author: Milo Norman
"""

from __future__ import annotations

import json
from datetime import datetime

from features.base import BaseFeature


class CalendarFeature(BaseFeature):

    name = "calendar"

    # --------------------------------------------------

    async def transform(self):

        features = {}

        earnings_rows = await self.storage.load("earnings")
        congress_rows = await self.storage.load("congress")

        # --------------------------------------------------
        # Earnings
        # --------------------------------------------------

        if earnings_rows:

            latest = json.loads(

                earnings_rows[0][4]

            )

            earnings = latest.get(

                "earnings",

                [],

            )

            features.update(

                self._earnings_features(

                    earnings

                )

            )

        # --------------------------------------------------
        # Congress
        # --------------------------------------------------

        if congress_rows:

            latest = json.loads(

                congress_rows[0][4]

            )

            trades = latest.get(

                "congress_trades",

                [],

            )

            features.update(

                self._congress_features(

                    trades

                )

            )

        return features

    # --------------------------------------------------

    def _earnings_features(

        self,

        earnings,

    ):

        today = datetime.utcnow().date()

        days_until = None

        for event in earnings:

            try:

                date = datetime.strptime(

                    event["date"],

                    "%Y-%m-%d",

                ).date()

            except Exception:

                continue

            difference = (

                date

                -

                today

            ).days

            if difference >= 0:

                if (

                    days_until is None

                    or

                    difference < days_until

                ):

                    days_until = difference

        return {

            "earnings_count": len(earnings),

            "days_until_earnings": (

                days_until

                if days_until is not None

                else -1

            ),

            "earnings_today": (

                days_until == 0

            ),

        }

    # --------------------------------------------------

    def _congress_features(

        self,

        trades,

    ):

        buys = 0
        sells = 0

        for trade in trades:

            transaction = (

                trade.get(

                    "transaction",

                    "",

                )

                .lower()

            )

            if "purchase" in transaction:

                buys += 1

            elif "sale" in transaction:

                sells += 1

        return {

            "congress_trade_count": len(trades),

            "congress_buy_count": buys,

            "congress_sell_count": sells,

            "congress_net_flow": buys - sells,

        }