"""
engine/scheduler.py

Clock-aligned scheduler for the Quant Engine.

Runs collection cycles aligned to real clock boundaries
instead of drifting over time.

Author: Milo Norman
"""

from __future__ import annotations

import asyncio

from engine.context import EngineContext
from engine.manager import EngineManager

from utils.dates import (
    seconds_until_next_minute,
)


class Scheduler:

    def __init__(

        self,

        context: EngineContext,

        manager: EngineManager,

    ):

        self.context = context

        self.manager = manager

        self.logger = context.logger

        self.running = False

        self.run_immediately = (

            context.config

            .get("engine", {})

            .get("run_immediately", True)

        )

    # ---------------------------------------------------------

    async def run(self):

        """
        Start the scheduler.

        Runs forever until stop() is called.
        """

        self.running = True

        self.logger.info(

            "Scheduler started."

        )

        # ------------------------------------------
        # Optional immediate run
        # ------------------------------------------

        if self.run_immediately:

            await self._run_cycle()

        # ------------------------------------------
        # Main loop
        # ------------------------------------------

        while self.running:

            wait = seconds_until_next_minute()

            self.logger.debug(

                "Sleeping %.2fs",

                wait,

            )

            await asyncio.sleep(wait)

            if not self.running:

                break

            await self._run_cycle()

    # ---------------------------------------------------------

    async def _run_cycle(self):

        try:

            await self.manager.collect()

        except Exception:

            self.logger.exception(

                "Collection cycle failed."

            )

    # ---------------------------------------------------------

    def stop(self):

        self.running = False

        self.logger.info(

            "Scheduler stopping."

        )

    # ---------------------------------------------------------

    @property
    def is_running(self):

        return self.running

    # ---------------------------------------------------------

    def summary(self):

        return {

            "running": self.running,

            "aligned": True,

            "run_immediately": self.run_immediately,

        }