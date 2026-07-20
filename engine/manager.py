"""
engine/manager.py

Main orchestration layer for the Quant Engine.

Coordinates:

- Collector Registry
- Dispatcher
- Pipeline
- Validator
- Storage

The manager itself contains almost no business logic.

Author: Milo Norman
"""

from __future__ import annotations

from engine.context import EngineContext
from engine.dispatcher import Dispatcher
from engine.pipeline import Pipeline
from engine.registry import CollectorRegistry
from engine.validator import Validator


class EngineManager:
    """
    Main orchestration class.

    Every collection cycle follows:

        Registry
            ↓
        Dispatcher
            ↓
        Pipeline
            ↓
        Validator
            ↓
        Storage
    """

    def __init__(
        self,
        context: EngineContext,
        registry: CollectorRegistry,
        dispatcher: Dispatcher,
        pipeline: Pipeline,
        validator: Validator,
        storage,
    ):

        self.context = context

        self.logger = context.logger

        self.metrics = context.metrics

        self.registry = registry

        self.dispatcher = dispatcher

        self.pipeline = pipeline

        self.validator = validator

        self.storage = storage

    # ---------------------------------------------------------

    async def collect(self):
        """
        Execute one complete collection cycle.
        """

        collectors = list(

            self.registry.all()

        )

        if not collectors:

            self.logger.warning(

                "No collectors registered."

            )

            return None

        self.logger.info(

            "Starting collection cycle (%s collectors)",

            len(collectors),

        )

        # ----------------------------------------------
        # Collect raw data
        # ----------------------------------------------

        results = await self.dispatcher.dispatch(

            collectors

        )

        # ----------------------------------------------
        # Ensure required collectors succeeded
        # ----------------------------------------------

        self.validator.validate_collector_results(

            results

        )

        # ----------------------------------------------
        # Merge results
        # ----------------------------------------------

        row = {}

        for result in results:

            row.update(

                result.features

            )

        # ----------------------------------------------
        # Generate engineered features
        # ----------------------------------------------

        row = await self.pipeline.process(

            row

        )

        # ----------------------------------------------
        # Final validation
        # ----------------------------------------------

        self.validator.validate(

            row

        )

        # ----------------------------------------------
        # Persist
        # ----------------------------------------------

        await self.storage.write(

            row

        )

        self.metrics.increment(

            "rows_written"

        )

        self.logger.info(

            "Collection cycle complete."

        )

        return row

    # ---------------------------------------------------------

    async def run_once(self):

        return await self.collect()

    # ---------------------------------------------------------

    async def shutdown(self):
        """
        Shutdown hook.

        Future versions will close HTTP clients,
        flush buffers and close DuckDB connections.
        """

        self.logger.info(

            "Engine shutting down."

        )

    # ---------------------------------------------------------

    def summary(self):

        return {

            "collectors": len(

                self.registry

            ),

            "pipeline_stages": len(

                self.pipeline

            ),

            "validator": self.validator.summary(),

        }