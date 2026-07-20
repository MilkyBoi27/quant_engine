"""
backtesting/strategy.py

Simple threshold trading strategy.

Author: Milo Norman
"""

from __future__ import annotations


class Strategy:

    def __init__(

        self,

        buy_threshold=0.005,

        sell_threshold=-0.005,

    ):

        """
        Thresholds represent predicted returns.

        Example:

        0.005 = +0.5%
        """

        self.buy_threshold = buy_threshold

        self.sell_threshold = sell_threshold

    # --------------------------------------------------

    def generate_signal(

        self,

        prediction,

    ):

        if prediction >= self.buy_threshold:

            return "BUY"

        if prediction <= self.sell_threshold:

            return "SELL"

        return "HOLD"