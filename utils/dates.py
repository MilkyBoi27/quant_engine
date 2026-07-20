"""
utils/dates.py

Centralised UTC date/time utilities.

Every timestamp in Quant Engine should originate from this file.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


UTC = timezone.utc


def utc_now() -> datetime:
    """Current UTC datetime."""
    return datetime.now(UTC)


def unix_timestamp() -> float:
    """Current Unix timestamp."""
    return utc_now().timestamp()


def iso_timestamp() -> str:
    """Current UTC ISO-8601 timestamp."""
    return utc_now().isoformat()


def floor_minute(dt: datetime | None = None) -> datetime:
    """Round down to the nearest minute."""
    dt = dt or utc_now()
    return dt.replace(second=0, microsecond=0)


def floor_hour(dt: datetime | None = None) -> datetime:
    """Round down to the nearest hour."""
    dt = dt or utc_now()
    return dt.replace(minute=0, second=0, microsecond=0)


def ceil_minute(dt: datetime | None = None) -> datetime:
    """Round up to the next minute."""
    dt = dt or utc_now()

    if dt.second == 0 and dt.microsecond == 0:
        return dt

    return floor_minute(dt) + timedelta(minutes=1)


def ceil_hour(dt: datetime | None = None) -> datetime:
    """Round up to the next hour."""
    dt = dt or utc_now()

    if (
        dt.minute == 0
        and dt.second == 0
        and dt.microsecond == 0
    ):
        return dt

    return floor_hour(dt) + timedelta(hours=1)


def seconds_until_next_minute() -> float:
    """Seconds until the next minute boundary."""
    return (ceil_minute() - utc_now()).total_seconds()


def seconds_until_next_hour() -> float:
    """Seconds until the next hour boundary."""
    return (ceil_hour() - utc_now()).total_seconds()


def market_date() -> str:
    """
    Returns YYYY-MM-DD.

    Used for partition names.
    """
    return utc_now().strftime("%Y-%m-%d")


def market_year() -> str:
    return utc_now().strftime("%Y")


def market_month() -> str:
    return utc_now().strftime("%m")


def market_day() -> str:
    return utc_now().strftime("%d")