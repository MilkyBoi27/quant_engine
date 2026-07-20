"""
engine/state.py

Runtime state tracking for the Quant Engine.

Every collector has an associated CollectorState which
stores runtime information such as health, latency,
failure counts and timestamps.

Author: Milo Norman
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Dict


# ---------------------------------------------------------
# Collector Status
# ---------------------------------------------------------

class CollectorStatus(str, Enum):
    """Current health status of a collector."""

    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    DISABLED = "disabled"


# ---------------------------------------------------------
# Individual Collector State
# ---------------------------------------------------------

@dataclass(slots=True)
class CollectorState:
    """Runtime information for a single collector."""

    name: str

    enabled: bool = True

    status: CollectorStatus = CollectorStatus.IDLE

    last_started: datetime | None = None

    last_success: datetime | None = None

    last_failure: datetime | None = None

    last_latency_ms: float = 0.0

    total_runs: int = 0

    successful_runs: int = 0

    failed_runs: int = 0

    consecutive_failures: int = 0

    last_error: str | None = None

    rows_collected: int = 0

    cache_hits: int = 0

    cache_misses: int = 0

    # -----------------------------------------------------

    @property
    def success_rate(self) -> float:

        if self.total_runs == 0:
            return 0.0

        return self.successful_runs / self.total_runs

    # -----------------------------------------------------

    @property
    def is_healthy(self) -> bool:

        return (
            self.enabled
            and self.status != CollectorStatus.FAILED
            and self.consecutive_failures < 5
        )

    # -----------------------------------------------------

    def start(self):

        self.status = CollectorStatus.RUNNING
        self.last_started = datetime.now(timezone.utc)

    # -----------------------------------------------------

    def succeed(
        self,
        latency_ms: float,
    ):

        self.status = CollectorStatus.SUCCESS

        self.total_runs += 1

        self.successful_runs += 1

        self.consecutive_failures = 0

        self.last_latency_ms = latency_ms

        self.last_success = datetime.now(timezone.utc)

        self.last_error = None

    # -----------------------------------------------------

    def fail(
        self,
        error: Exception | str,
    ):

        self.status = CollectorStatus.FAILED

        self.total_runs += 1

        self.failed_runs += 1

        self.consecutive_failures += 1

        self.last_failure = datetime.now(timezone.utc)

        self.last_error = str(error)


# ---------------------------------------------------------
# Engine State
# ---------------------------------------------------------

class EngineState:
    """
    Stores runtime state for every collector.

    Acts as the central source of truth for
    engine health.
    """

    def __init__(self):

        self._collectors: Dict[str, CollectorState] = {}

    # -----------------------------------------------------

    def register(
        self,
        collector_name: str,
    ):

        if collector_name not in self._collectors:

            self._collectors[collector_name] = CollectorState(

                name=collector_name,

            )

    # -----------------------------------------------------

    def unregister(
        self,
        collector_name: str,
    ):

        self._collectors.pop(

            collector_name,

            None,

        )

    # -----------------------------------------------------

    def get(
        self,
        collector_name: str,
    ) -> CollectorState:

        return self._collectors[collector_name]

    # -----------------------------------------------------

    def all(self):

        return self._collectors.values()

    # -----------------------------------------------------

    @property
    def healthy_collectors(self):

        return sum(

            state.is_healthy

            for state in self._collectors.values()

        )

    # -----------------------------------------------------

    @property
    def unhealthy_collectors(self):

        return len(self._collectors) - self.healthy_collectors

    # -----------------------------------------------------

    @property
    def success_rate(self):

        total_runs = sum(

            state.total_runs

            for state in self._collectors.values()

        )

        if total_runs == 0:

            return 0.0

        successes = sum(

            state.successful_runs

            for state in self._collectors.values()

        )

        return successes / total_runs

    # -----------------------------------------------------

    def summary(self):

        return {

            "collectors": len(self._collectors),

            "healthy": self.healthy_collectors,

            "unhealthy": self.unhealthy_collectors,

            "overall_success_rate": round(
                self.success_rate,
                3,
            ),

        }