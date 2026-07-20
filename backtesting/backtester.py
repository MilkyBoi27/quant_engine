"""
backtesting/backtester.py

Simple backtesting engine.

Author: Milo Norman
"""

from __future__ import annotations


class Backtester:

    def __init__(

        self,

        model,

        strategy,

        initial_cash=10_000,

    ):

        self.model = model

        self.strategy = strategy

        self.initial_cash = initial_cash

    # --------------------------------------------------

    def run(

        self,

        X,

        returns,

    ):

        """
        Parameters
        ----------
        X : Feature matrix

        returns : Actual future returns
        """

        cash = self.initial_cash

        equity_curve = [cash]

        trades = []

        predictions = self.model.predict(

            X,

        )

        for prediction, actual_return in zip(

            predictions,

            returns,

        ):

            signal = self.strategy.generate_signal(

                prediction,

            )

            pnl = 0

            if signal == "BUY":

                pnl = cash * actual_return

            elif signal == "SELL":

                pnl = -cash * actual_return

            cash += pnl

            equity_curve.append(

                cash,

            )

            trades.append(

                {

                    "prediction": prediction,

                    "signal": signal,

                    "actual_return": actual_return,

                    "pnl": pnl,

                    "equity": cash,

                }

            )

        return {

            "initial_cash": self.initial_cash,

            "final_cash": cash,

            "profit": cash - self.initial_cash,

            "equity_curve": equity_curve,

            "trades": trades,

        }