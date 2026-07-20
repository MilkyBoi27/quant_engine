"""
engine/pipeline.py

Quant Engine data pipeline.

Responsible for:

- Combining collector output
- Running feature generators
- Validating intermediate results
- Returning a completed feature row

Author: Milo Norman
"""

from __future__ import annotations

from typing import Any

from engine.context import EngineContext


class Pipeline:
    """
    Runs every feature generation stage.

    The pipeline itself performs no calculations.
    It simply orchestrates feature modules.
    """

    def __init__(self, context: EngineContext):

        self.context = context

        self.logger = context.logger

        self.metrics = context.metrics

        self.stages: list[Any] = []

    # --------------------------------------------------

    def register(self, stage: Any) -> None:
        """
        Register a feature stage.

        Every stage must implement

            process(row: dict) -> dict
        """

        self.stages.append(stage)

        self.logger.info(
            "Registered pipeline stage: %s",
            stage.__class__.__name__,
        )

    # --------------------------------------------------

    def unregister(self, stage: Any):

        if stage in self.stages:

            self.stages.remove(stage)

    # --------------------------------------------------

    def clear(self):

        self.stages.clear()

    # --------------------------------------------------

    async def process(
        self,
        row: dict,
    ) -> dict:

        """
        Execute every pipeline stage.
        """

        current = row

        for stage in self.stages:

            self.logger.debug(

                "Running %s",

                stage.__class__.__name__,

            )

            current = await stage.process(
                current
            )

        return current

    # --------------------------------------------------

    def __len__(self):

        return len(self.stages)

    # --------------------------------------------------

    def summary(self):

        return [

            stage.__class__.__name__

            for stage in self.stages

        ]