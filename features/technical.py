"""
features/technical.py

Technical indicator feature engineering.

Generates technical indicators from stored
historical Alpaca market data.

Author: Milo Norman
"""

from __future__ import annotations

import json
import math

from features.base import BaseFeature


def generate_features(row: dict) -> dict:
    """
    Generate technical features from current row data.

    This is a synchronous wrapper for immediate use in main.py.
    For more advanced feature engineering, use TechnicalFeature class
    with async/await and storage manager.

    Parameters
    ----------
    row : dict
        Current data row with price fields from collectors

    Returns
    -------
    dict
        Dictionary of computed technical indicators
    """
    features = {}

    # Find all price fields (fields ending with _close)
    close_keys = [
        key for key in row.keys()
        if key.endswith("_close") and isinstance(row[key], (int, float))
    ]

    for close_key in close_keys:
        ticker = close_key.replace("_close", "")

        # Try to get price data
        price = row.get(close_key)

        if price is None or not isinstance(price, (int, float)):
            continue

        # For simple features with single datapoint, use placeholder values
        # In a real scenario, you'd have historical data
        features[f"{ticker}_last_close"] = price

    return features


class TechnicalFeature(BaseFeature):

    name = "technical"

    # --------------------------------------------------

    async def transform(self):

        rows = await self.storage.load("alpaca")

        if len(rows) < 20:
            return {}

        history = []

        for row in rows[:20]:

            history.append(

                json.loads(row[4])

            )

        features = {}

        close_keys = [

            key

            for key in history[0]

            if key.endswith("_close")

        ]

        for key in close_keys:

            prices = [

                snapshot[key]

                for snapshot in reversed(history)

            ]

            ticker = key.replace(

                "_close",

                "",

            )

            features.update(

                {

                    f"{ticker}_sma_5": self.sma(prices, 5),

                    f"{ticker}_sma_20": self.sma(prices, 20),

                    f"{ticker}_ema_5": self.ema(prices, 5),

                    f"{ticker}_rsi_14": self.rsi(prices, 14),

                    f"{ticker}_volatility_20": self.volatility(prices),

                }

            )

        return features

    # --------------------------------------------------

    def sma(

        self,

        prices,

        period,

    ):

        return sum(

            prices[-period:]

        ) / period

    # --------------------------------------------------

    def ema(

        self,

        prices,

        period,

    ):

        alpha = 2 / (period + 1)

        ema = prices[0]

        for price in prices[1:]:

            ema = (

                alpha * price

                +

                (1 - alpha) * ema

            )

        return ema

    # --------------------------------------------------

    def volatility(

        self,

        prices,

    ):

        returns = []

        for i in range(

            1,

            len(prices),

        ):

            returns.append(

                (

                    prices[i]

                    -

                    prices[i - 1]

                )

                /

                prices[i - 1]

            )

        mean = sum(returns) / len(returns)

        variance = sum(

            (

                r - mean

            ) ** 2

            for r in returns

        ) / len(returns)

        return math.sqrt(

            variance

        )

    # --------------------------------------------------

    def rsi(

        self,

        prices,

        period,

    ):

        gains = []

        losses = []

        for i in range(

            1,

            period + 1,

        ):

            change = (

                prices[i]

                -

                prices[i - 1]

            )

            if change >= 0:

                gains.append(change)

                losses.append(0)

            else:

                gains.append(0)

                losses.append(

                    abs(change)

                )

        average_gain = sum(gains) / period

        average_loss = sum(losses) / period

        if average_loss == 0:

            return 100

        rs = (

            average_gain

            /

            average_loss

        )

        return 100 - (

            100

            /

            (

                1 + rs

            )

        )