"""
features/validation.py

Data validation for collected datapoints.

Ensures that:
- All required fields are present
- No NaN or None values in critical fields
- Data types are correct
- Timestamp is valid

Author: Milo Norman
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any


def validate_row(row: dict[str, Any]) -> bool:
    """
    Validate a collected datapoint.

    Parameters
    ----------
    row : dict
        Data row containing timestamp and features from collectors

    Returns
    -------
    bool
        True if row passes all validation checks, False otherwise
    """

    # Check required fields
    if not _has_required_fields(row):
        return False

    # Check timestamp validity
    if not _validate_timestamp(row.get("timestamp")):
        return False

    # Check for NaN/None values in critical fields
    if _has_invalid_values(row):
        return False

    # Check numeric fields are actually numeric
    if not _validate_numeric_types(row):
        return False

    return True


def _has_required_fields(row: dict[str, Any]) -> bool:
    """
    Check that row has minimum required fields.

    Required fields:
    - timestamp: Present and not None
    """
    required = ["timestamp"]

    for field in required:
        if field not in row or row[field] is None:
            return False

    return True


def _validate_timestamp(timestamp: Any) -> bool:
    """
    Validate that timestamp is a valid datetime object.

    Parameters
    ----------
    timestamp : Any
        Value to validate

    Returns
    -------
    bool
        True if valid datetime, False otherwise
    """
    if not isinstance(timestamp, datetime):
        return False

    # Ensure it''s in UTC
    if timestamp.tzinfo is None or timestamp.tzinfo != timezone.utc:
        return False

    return True


def _has_invalid_values(row: dict[str, Any]) -> bool:
    """
    Check for NaN, None, or infinity values in numeric fields.

    Skips timestamp and string/list fields.

    Parameters
    ----------
    row : dict
        Data row to check

    Returns
    -------
    bool
        True if invalid values found, False if all valid
    """
    for key, value in row.items():
        # Skip timestamp
        if key == "timestamp":
            continue

        # Skip string fields
        if isinstance(value, str):
            continue

        # Skip list/dict fields
        if isinstance(value, (list, dict)):
            continue

        # Skip None for optional fields (except critical ones)
        if value is None:
            continue

        # Check for NaN
        if isinstance(value, float):
            if math.isnan(value) or math.isinf(value):
                return True

    return False


def _validate_numeric_types(row: dict[str, Any]) -> bool:
    """
    Validate that numeric fields are actually numbers.

    Fields ending with these suffixes should be numeric:
    - _close, _open, _high, _low: price data
    - _volume, _count: count data
    - _temp, _humidity, _pressure: sensor data
    - _stars, _forks, _watchers: statistic data

    Parameters
    ----------
    row : dict
        Data row to validate

    Returns
    -------
    bool
        True if all numeric fields have correct types, False otherwise
    """
    numeric_suffixes = (
        "_close", "_open", "_high", "_low",
        "_volume", "_count", "_trade_count",
        "_temp", "_humidity", "_pressure",
        "_stars", "_forks", "_watchers",
        "_wind_speed", "_wind_direction",
        "_cloud_cover", "_rain_1h",
        "_speed", "_size",
        "_average", "_ratio", "_balance"
    )

    for key, value in row.items():
        # Check if this should be numeric
        if any(key.endswith(suffix) for suffix in numeric_suffixes):
            # Should be numeric type (int or float)
            if value is not None and not isinstance(value, (int, float)):
                return False

    return True


def check_required_sources(
    row: dict[str, Any],
    required_sources: list[str],
    errors: list[str]
) -> bool:
    """
    Check that all required data sources are present.

    Parameters
    ----------
    row : dict
        Data row to check
    required_sources : list
        List of required collector names (e.g., ["alpaca", "fred", "news"])
    errors : list
        List of failed sources from collectors

    Returns
    -------
    bool
        True if all required sources are present, False otherwise
    """
    missing = [source for source in required_sources if source in errors]
    return len(missing) == 0


def get_data_completeness(row: dict[str, Any]) -> float:
    """
    Calculate data completeness as percentage of non-None numeric fields.

    Parameters
    ----------
    row : dict
        Data row to analyze

    Returns
    -------
    float
        Percentage of fields with data (0.0 to 1.0)
    """
    if not row:
        return 0.0

    total_fields = 0
    filled_fields = 0

    for key, value in row.items():
        # Skip timestamp
        if key == "timestamp":
            continue

        # Skip string fields
        if isinstance(value, str):
            continue

        # Skip list/dict fields
        if isinstance(value, (list, dict)):
            continue

        total_fields += 1

        # Count non-None, non-NaN values
        if value is not None:
            if isinstance(value, float):
                if not (math.isnan(value) or math.isinf(value)):
                    filled_fields += 1
            else:
                filled_fields += 1

    if total_fields == 0:
        return 0.0

    return filled_fields / total_fields
