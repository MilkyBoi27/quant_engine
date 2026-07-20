"""
engine/metrics.py

Engine-level metrics and reporting.

Unlike utils.metrics, this module provides
high-level engine statistics and summaries.

Author: Milo Norman
"""

from __future__ import annotations

from datetime import datetime, timezone

from engine.context import EngineContext


class EngineMetrics:

    def __init__(

        self,

        context: EngineContext,

    ):

        self.context = context

        self.logger = context.logger

        self.metrics = context.metrics

        self.started = datetime.now(timezone.utc)

    # ---------------------------------------------------------

    @property
    def uptime_seconds(self):

        return (

            datetime.now(timezone.utc)

            - self.started

        ).total_seconds()

    # ---------------------------------------------------------

    def snapshot(self):

        """
        Return current engine metrics.
        """

        return {

            "uptime_seconds":

                round(

                    self.uptime_seconds,

                    2,

                ),

            "collector_success":

                self.metrics.get(

                    "collector_success",

                    0,

                ),

            "collector_failure":

                self.metrics.get(

                    "collector_failure",

                    0,

                ),

            "rows_written":

                self.metrics.get(

                    "rows_written",

                    0,

                ),

            "validation_failures":

                self.metrics.get(

                    "validation_failure",

                    0,

                ),

        }

    # ---------------------------------------------------------

    def report(self):

        report = self.snapshot()

        self.logger.info(

            "Engine Metrics"

        )

        for key, value in report.items():

            self.logger.info(

                "%s: %s",

                key,

                value,

            )

        return report

    # ---------------------------------------------------------

    def reset(self):

        self.metrics.reset()

        self.started = datetime.now(

            timezone.utc

        )

    def get(
            self,
            name: str,
            default=0,
    ):
        return self.counters.get(
            name,
            default,
        )