"""
engine/dispatcher.py

Concurrent task dispatcher for the Quant Engine.

Responsible for:

- Concurrent execution
- Timeouts
- Retry handling
- Concurrency limiting
- Runtime metrics
- Collector state updates

Author: Milo Norman
"""

from __future__ import annotations

import asyncio
import time
from typing import Any

from engine.context import EngineContext


class Dispatcher:
    """
    Executes asynchronous tasks safely.

    The dispatcher is completely generic and can
    execute collectors, feature generation,
    storage tasks or model inference.
    """

    def __init__(
        self,
        context: EngineContext,
    ):

        self.context = context

        self.logger = context.logger

        self.metrics = context.metrics

        self.state = context.state

        self.max_concurrent = (
            context.config
            .get("engine", {})
            .get("max_concurrent", 10)
        )

        self.timeout = (
            context.config
            .get("engine", {})
            .get("timeout", 30)
        )

        self.retries = (
            context.config
            .get("engine", {})
            .get("retries", 2)
        )

        self.semaphore = asyncio.Semaphore(
            self.max_concurrent
        )

    # ---------------------------------------------------------

    async def _execute_once(
        self,
        task: Any,
    ):

        async with self.semaphore:

            return await asyncio.wait_for(

                task.fetch(),

                timeout=self.timeout,

            )

    # ---------------------------------------------------------

    async def execute(
        self,
        task: Any,
    ):

        """
        Execute a task with retry logic.
        """

        collector_state = self.state.get(
            task.name
        )

        collector_state.start()

        start = time.perf_counter()

        error = None

        for attempt in range(

            self.retries + 1

        ):

            try:

                result = await self._execute_once(
                    task
                )

                latency = (

                    time.perf_counter() - start

                ) * 1000

                collector_state.succeed(
                    latency
                )

                self.metrics.increment(
                    "collector_success"
                )

                self.metrics.record_latency(
                    task.name,
                    latency,
                )

                return result

            except Exception as exc:

                error = exc

                self.logger.warning(

                    "%s failed (%s/%s)",

                    task.name,

                    attempt + 1,

                    self.retries + 1,

                )

        collector_state.fail(error)

        self.metrics.increment(
            "collector_failure"
        )

        return error

    # ---------------------------------------------------------

    async def dispatch(
        self,
        tasks: list[Any],
    ) -> list[Any]:

        """
        Run every task concurrently.
        """

        self.logger.info(

            "Dispatching %s tasks.",

            len(tasks),

        )

        results = await asyncio.gather(

            *[
                self.execute(task)

                for task in tasks

            ],

            return_exceptions=False,

        )

        return results