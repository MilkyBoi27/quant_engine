"""
engine/health.py

Health monitoring for the Quant Engine.

Responsible for:

- Collector health
- Engine health
- Runtime statistics
- Readiness checks
- Liveness checks

Author: Milo Norman
"""

from __future__ import annotations

from enum import Enum

from engine.context import EngineContext


class HealthStatus(str, Enum):

    HEALTHY = "healthy"

    DEGRADED = "degraded"

    UNHEALTHY = "unhealthy"


class Health:

    def __init__(

        self,

        context: EngineContext,

    ):

        self.context = context

        self.logger = context.logger

        self.state = context.state

    # ---------------------------------------------------------

    def collector_status(
        self,
        name: str,
    ):

        """
        Get health for a single collector.
        """

        state = self.state.get(name)

        return {

            "name": state.name,

            "status": state.status.value,

            "healthy": state.is_healthy,

            "enabled": state.enabled,

            "last_success": state.last_success,

            "last_failure": state.last_failure,

            "latency_ms": state.last_latency_ms,

            "success_rate": round(

                state.success_rate,

                3,

            ),

            "consecutive_failures":

                state.consecutive_failures,

        }

    # ---------------------------------------------------------

    def collectors(self):

        """
        Return health for every collector.
        """

        return [

            self.collector_status(

                collector.name,

            )

            for collector

            in self.state.all()

        ]

    # ---------------------------------------------------------

    def readiness(self):

        """
        Can the engine accept work?
        """

        if self.state.unhealthy_collectors:

            return False

        return True

    # ---------------------------------------------------------

    def liveness(self):

        """
        Is the engine alive?
        """

        return True

    # ---------------------------------------------------------

    def status(self):

        """
        Overall engine health.
        """

        unhealthy = self.state.unhealthy_collectors

        total = len(

            list(

                self.state.all()

            )

        )

        if unhealthy == 0:

            overall = HealthStatus.HEALTHY

        elif unhealthy < total:

            overall = HealthStatus.DEGRADED

        else:

            overall = HealthStatus.UNHEALTHY

        return {

            "status": overall.value,

            "ready": self.readiness(),

            "alive": self.liveness(),

            "collectors": total,

            "healthy":

                self.state.healthy_collectors,

            "unhealthy":

                unhealthy,

            "success_rate":

                round(

                    self.state.success_rate,

                    3,

                ),

        }

    # ---------------------------------------------------------

    def summary(self):

        """
        Human-readable summary.
        """

        report = self.status()

        self.logger.info(

            "Engine Status: %s",

            report["status"],

        )

        self.logger.info(

            "Collectors: %s/%s healthy",

            report["healthy"],

            report["collectors"],

        )

        self.logger.info(

            "Overall success rate %.2f%%",

            report["success_rate"] * 100,

        )

        return report