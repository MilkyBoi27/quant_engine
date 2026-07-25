"""
storage/parquet.py

Parquet file storage for datapoints.

Saves collected data to parquet files for efficient
columnar storage and analysis.

Author: Milo Norman
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger("QuantEngine")

PARQUET_DIR = Path("data/parquet")


def save_row(row: dict[str, Any]) -> bool:
    """
    Save a data row to parquet storage.

    Parameters
    ----------
    row : dict
        Data row with timestamp and features

    Returns
    -------
    bool
        True if saved successfully, False otherwise

    Notes
    -----
    For now, this is a simple JSON-based storage.
    In production, consider using:
    - pandas.DataFrame.to_parquet()
    - PyArrow parquet writer
    """
    try:
        # Create data directory if it doesn''t exist
        PARQUET_DIR.mkdir(parents=True, exist_ok=True)

        # Use timestamp to create daily files
        timestamp = row.get("timestamp")
        if not timestamp:
            logger.error("Cannot save row without timestamp")
            return False

        # Create daily parquet file name
        if hasattr(timestamp, "date"):
            date_str = timestamp.date().isoformat()
        else:
            logger.error("Invalid timestamp format")
            return False

        file_path = PARQUET_DIR / f"data_{date_str}.jsonl"

        # Append row as JSON line
        with open(file_path, "a") as f:
            # Convert datetime to ISO format for JSON serialization
            row_copy = row.copy()
            if isinstance(row_copy.get("timestamp"), datetime):
                row_copy["timestamp"] = row_copy["timestamp"].isoformat()

            json.dump(row_copy, f)
            f.write("\n")

        logger.info(f"Saved row to {file_path.name}")
        return True

    except Exception as e:
        logger.error(f"Failed to save row: {e}")
        return False


def load_rows(date: str | None = None) -> list[dict[str, Any]]:
    """
    Load rows from parquet storage.

    Parameters
    ----------
    date : str, optional
        ISO date string (YYYY-MM-DD). If None, load latest.

    Returns
    -------
    list
        List of data rows
    """
    try:
        if date:
            file_path = PARQUET_DIR / f"data_{date}.jsonl"
        else:
            # Get latest file
            files = sorted(PARQUET_DIR.glob("data_*.jsonl"))
            if not files:
                return []
            file_path = files[-1]

        if not file_path.exists():
            logger.warning(f"No data file found: {file_path}")
            return []

        rows = []
        with open(file_path, "r") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))

        return rows

    except Exception as e:
        logger.error(f"Failed to load rows: {e}")
        return []
