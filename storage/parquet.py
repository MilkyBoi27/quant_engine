"""
Parquet storage backend for Quant Engine.

Stores one Parquet file per day in data/parquet/.

Author: Milo Norman
"""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

logger = logging.getLogger("QuantEngine")

PARQUET_DIR = Path("data/parquet")
PARQUET_DIR.mkdir(parents=True, exist_ok=True)


def _serialise_row(row: dict[str, Any]) -> dict[str, Any]:
    """
    Convert unsupported objects into Parquet-compatible values.
    """

    clean = {}

    for key, value in row.items():

        if isinstance(value, datetime):
            clean[key] = value.isoformat()

        elif isinstance(value, (list, dict)):
            # Store nested objects as JSON strings
            import json
            clean[key] = json.dumps(value)

        else:
            clean[key] = value

    return clean


def save_row(row: dict[str, Any]) -> bool:

    try:

        timestamp = row.get("timestamp")

        if not isinstance(timestamp, datetime):
            logger.error("Row missing valid timestamp.")
            return False

        date_str = timestamp.date().isoformat()

        file_path = PARQUET_DIR / f"data_{date_str}.parquet"

        row = _serialise_row(row)

        new_table = pa.Table.from_pylist([row])

        if file_path.exists():

            old_table = pq.read_table(file_path)

            table = pa.concat_tables(
                [old_table, new_table],
                promote=True,
            )

        else:

            table = new_table

        pq.write_table(
            table,
            file_path,
            compression="snappy",
        )

        logger.info(
            f"Saved row to {file_path.name} "
            f"({table.num_rows} rows)"
        )

        return True

    except Exception as e:

        logger.exception(e)

        return False


def load_rows(date: str | None = None):

    try:

        if date:

            file_path = PARQUET_DIR / f"data_{date}.parquet"

        else:

            files = sorted(PARQUET_DIR.glob("data_*.parquet"))

            if not files:
                return []

            file_path = files[-1]

        if not file_path.exists():
            return []

        table = pq.read_table(file_path)

        return table.to_pylist()

    except Exception as e:

        logger.exception(e)

        return []