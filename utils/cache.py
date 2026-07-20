import json
from pathlib import Path

CACHE = Path("data/cache")

CACHE.mkdir(
    parents=True,
    exist_ok=True
)


def write_cache(name, data):

    with open(
        CACHE / f"{name}.json",
        "w"
    ) as f:

        json.dump(data, f)


def read_cache(name):

    file = CACHE / f"{name}.json"

    if not file.exists():

        return None

    with open(file) as f:

        return json.load(f)