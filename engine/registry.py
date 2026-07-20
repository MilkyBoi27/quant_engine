"""
engine/registry.py

Collector registration and lookup.
"""

from __future__ import annotations

from typing import Dict, Iterable

from collectors.base import BaseCollector


class CollectorRegistry:
    """
    Stores every enabled collector.

    The manager never instantiates collectors directly.
    It asks the registry for them.
    """

    def __init__(self):

        self._collectors: Dict[str, BaseCollector] = {}

    # ---------------------------------------------

    def register(
        self,
        collector: BaseCollector,
    ) -> None:

        name = collector.name.lower()

        if name in self._collectors:
            raise ValueError(
                f"Collector '{name}' already registered."
            )

        self._collectors[name] = collector

    # ---------------------------------------------

    def unregister(
        self,
        name: str,
    ) -> None:

        self._collectors.pop(
            name.lower(),
            None,
        )

    # ---------------------------------------------

    def get(
        self,
        name: str,
    ) -> BaseCollector:

        return self._collectors[name.lower()]

    # ---------------------------------------------

    def all(self) -> Iterable[BaseCollector]:

        return self._collectors.values()

    # ---------------------------------------------

    def names(self):

        return list(self._collectors.keys())

    # ---------------------------------------------

    def __contains__(
        self,
        name: str,
    ) -> bool:

        return name.lower() in self._collectors

    # ---------------------------------------------

    def __len__(self):

        return len(self._collectors)