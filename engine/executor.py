"""
engine/executor.py

Runs collectors concurrently.
"""

from __future__ import annotations

import asyncio

from utils.metrics import metrics


class CollectorExecutor:

    def __init__(
        self,
        timeout: float = 30,
    ):

        self.timeout = timeout

    # --------------------------------------

    async def execute(
        self,
        collector,
    ):

        timer = metrics.timer()

        try:

            result = await asyncio.wait_for(

                collector.fetch(),

                timeout=self.timeout,

            )

            metrics.increment(
                f"{collector.name}_success"
            )

            return result

        except Exception:

            metrics.increment(
                f"{collector.name}_failure"
            )

            raise

        finally:

            metrics.stop_timer(

                f"{collector.name}_latency",

                timer,

            )

    # --------------------------------------

    async def execute_all(
        self,
        collectors,
    ):

        tasks = [

            self.execute(c)

            for c in collectors

        ]

        return await asyncio.gather(

            *tasks,

            return_exceptions=True,

        )