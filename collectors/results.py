"""
collectors/results.py

Standard result object returned by every collector.

Author: Milo Norman
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class CollectorResult:
    """
    Standard output returned by every collector.
    """

    source: str

    success: bool

    features: dict[str, Any] = field(default_factory=dict)

    metadata: dict[str, Any] = field(default_factory=dict)

    errors: list[str] = field(default_factory=list)

    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    latency_ms: float = 0.0

    # --------------------------------------------------

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    # --------------------------------------------------

    @property
    def feature_count(self) -> int:
        return len(self.features)

    # --------------------------------------------------

    @classmethod
    def ok(
        cls,
        source: str,
        features: dict[str, Any],
        metadata: dict[str, Any] | None = None,
        latency_ms: float = 0.0,
    ) -> "CollectorResult":

        return cls(
            source=source,
            success=True,
            features=features,
            metadata=metadata or {},
            latency_ms=latency_ms,
        )

    # --------------------------------------------------

    @classmethod
    def failure(
        cls,
        source: str,
        error: str,
        metadata: dict[str, Any] | None = None,
    ) -> "CollectorResult":

        return cls(
            source=source,
            success=False,
            metadata=metadata or {},
            errors=[error],
        )