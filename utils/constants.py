from pathlib import Path

PROJECT_NAME = "Quant Engine"

VERSION = "4.0"

UTC = "UTC"

DEFAULT_TIMEOUT = 20

MAX_RETRIES = 5

CACHE_DIRECTORY = Path("data/cache")

RAW_DATA_DIRECTORY = Path("data/raw")

PROCESSED_DIRECTORY = Path("data/processed")

LOG_DIRECTORY = Path("data/logs")

PARQUET_COMPRESSION = "zstd"

HTTP_USER_AGENT = (
    "QuantEngine/4.0"
)

SUPPORTED_INTERVALS = {
    "1s",
    "5s",
    "15s",
    "1m",
    "5m",
    "15m",
    "1h",
    "1d",
}