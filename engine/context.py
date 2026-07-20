"""
engine/context.py

Global runtime context for Quant Engine.

Every component receives a single EngineContext instead
of dozens of constructor arguments.

Author: Milo Norman
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from utils.config import load_config
from utils.logger import get_logger
from utils.metrics import metrics

from engine.registry import CollectorRegistry
from engine.state import EngineState

state: EngineState

# ---------------------------------------------------------
# Runtime Paths
# ---------------------------------------------------------

@dataclass(slots=True)
class RuntimePaths:

    root: Path = Path(".")

    data: Path = Path("data")

    raw: Path = Path("data/raw")

    processed: Path = Path("data/processed")

    cache: Path = Path("data/cache")

    logs: Path = Path("data/logs")

    models: Path = Path("data/models")

    features: Path = Path("data/features")

    def create(self):

        """
        Create every directory if missing.
        """

        for path in (

            self.data,

            self.raw,

            self.processed,

            self.cache,

            self.logs,

            self.models,

            self.features,

        ):

            path.mkdir(

                parents=True,

                exist_ok=True,

            )


# ---------------------------------------------------------
# Engine Context
# ---------------------------------------------------------

@dataclass(slots=True)
class EngineContext:

    """
    Shared runtime object.

    Every major component receives one
    EngineContext instance.

    Available everywhere:

        context.logger

        context.metrics

        context.registry

        context.config

        context.paths
    """

    config: dict

    logger: Any

    registry: CollectorRegistry

    metrics: Any

    paths: RuntimePaths

    started: Any = field(default=None)

    debug: bool = False

    version: str = "4.0"


# ---------------------------------------------------------
# Factory
# ---------------------------------------------------------

def create_context(

    config_file: str = "config.yaml",

) -> EngineContext:

    """
    Create the runtime context.

    This is only called once.

    Everything else receives the resulting
    EngineContext.
    """

    config = load_config(

        config_file

    )

    logger = get_logger(

        "QuantEngine"

    )

    registry = CollectorRegistry()

    paths = RuntimePaths()

    paths.create()

    state = EngineState()

    context = EngineContext(

        config=config,

        logger=logger,

        registry=registry,

        metrics=metrics,

        state=state,

        paths=paths,

        debug=config.get(

            "engine",

            {}

        ).get(

            "debug",

            False,

        ),

    )

    logger.info(

        "EngineContext initialised."

    )

    return context