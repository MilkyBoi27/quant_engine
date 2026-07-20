"""
backtesting/metrics.py

Performance metrics for backtesting.

Author: Milo Norman
"""

from __future__ import annotations

import numpy as np


class Metrics:

    # --------------------------------------------------

    @staticmethod
    def calculate(results):

        equity = np.array(

            results["equity_curve"],

            dtype=float,

        )

        trades = results["trades"]

        returns = np.diff(equity) / equity[:-1]

        total_return = (

            equity[-1] - equity[0]

        ) / equity[0]

        # ----------------------------------------------

        if len(returns):

            sharpe = (

                np.mean(returns)

                /

                np.std(returns)

            ) * np.sqrt(252)

        else:

            sharpe = 0

        # ----------------------------------------------

        running_max = np.maximum.accumulate(

            equity,

        )

        drawdown = (

            equity - running_max

        ) / running_max

        max_drawdown = np.min(

            drawdown,

        )

        # ----------------------------------------------

        wins = sum(

            trade["pnl"] > 0

            for trade in trades

        )

        losses = sum(

            trade["pnl"] < 0

            for trade in trades

        )

        win_rate = (

            wins / len(trades)

            if trades

            else 0

        )

        # ----------------------------------------------

        gross_profit = sum(

            trade["pnl"]

            for trade in trades

            if trade["pnl"] > 0

        )

        gross_loss = abs(

            sum(

                trade["pnl"]

                for trade in trades

                if trade["pnl"] < 0

            )

        )

        profit_factor = (

            gross_profit / gross_loss

            if gross_loss > 0

            else float("inf")

        )

        # ----------------------------------------------

        return {

            "total_return": total_return,

            "sharpe_ratio": sharpe,

            "max_drawdown": max_drawdown,

            "win_rate": win_rate,

            "profit_factor": profit_factor,

            "trades": len(trades),

        }