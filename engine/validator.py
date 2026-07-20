"""
engine/validator.py

Validation engine for Quant Engine.

Responsible for validating every completed row before
it is written to storage.

Checks include:

- Required fields
- Missing values
- NaN / Infinity
- Numeric types
- Timestamp validity
- Duplicate timestamps
- Collector completeness

Author: Milo Norman
"""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any

from engine.context import EngineContext


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class Validator:

    def __init__(
        self,
        context: EngineContext,
    ):

        self.context = context

        self.logger = context.logger

        self.config = context.config

        self.metrics = context.metrics

        self.required_fields = (
            self.config
            .get("validation", {})
            .get("required_fields", [])
        )

    # -------------------------------------------------

    def validate(
        self,
        row: dict[str, Any],
    ) -> None:

        """
        Run every validation step.

        Raises
        ------
        ValidationError
        """

        self._validate_required(row)

        self._validate_timestamp(row)

        self._validate_missing(row)

        self._validate_numeric(row)

        self._validate_duplicates(row)

    # -------------------------------------------------

    def _validate_required(
        self,
        row: dict,
    ):

        missing = []

        for field in self.required_fields:

            if field not in row:

                missing.append(field)

        if missing:

            raise ValidationError(

                f"Missing required fields: {missing}"

            )

    # -------------------------------------------------

    def _validate_timestamp(
        self,
        row: dict,
    ):

        timestamp = row.get("timestamp")

        if timestamp is None:

            raise ValidationError(

                "Timestamp missing."

            )

        if not isinstance(
            timestamp,
            datetime,
        ):

            raise ValidationError(

                "Timestamp must be datetime."

            )

    # -------------------------------------------------

    def _validate_missing(
        self,
        row: dict,
    ):

        for key, value in row.items():

            if value is None:

                raise ValidationError(

                    f"{key} is None"

                )

    # -------------------------------------------------

    def _validate_numeric(
        self,
        row: dict,
    ):

        for key, value in row.items():

            if isinstance(

                value,

                (int, float),

            ):

                if math.isnan(value):

                    raise ValidationError(

                        f"{key} is NaN"

                    )

                if math.isinf(value):

                    raise ValidationError(

                        f"{key} is Infinite"

                    )

    # -------------------------------------------------

    def _validate_duplicates(
        self,
        row: dict,
    ):

        """
        Placeholder.

        Eventually checks DuckDB for duplicate
        timestamps.
        """

        return

    # -------------------------------------------------

    def validate_collector_results(
        self,
        results,
    ):

        """
        Ensure every required collector succeeded.
        """

        failures = []

        for result in results:

            if isinstance(
                result,
                Exception,
            ):

                failures.append(result)

                continue

            if not result.success:

                failures.append(result.source)

        if failures:

            raise ValidationError(

                f"Collectors failed: {failures}"

            )

    # -------------------------------------------------

    def summary(self):

        return {

            "required_fields": len(

                self.required_fields

            ),

            "validator": self.__class__.__name__,

        }