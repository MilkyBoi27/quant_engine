import logging
from pathlib import Path

LOG_PATH = Path("data/logs")

LOG_PATH.mkdir(
    parents=True,
    exist_ok=True
)


def get_logger(name):

    logger = logging.getLogger(name)

    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_PATH / "engine.log"
    )

    file_handler.setFormatter(formatter)

    console = logging.StreamHandler()

    console.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console)

    return logger