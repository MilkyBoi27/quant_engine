"""
features/base.py

Base class for all feature engineering modules.

Each feature module transforms stored collector data into
model-ready numerical features.

Author: Milo Norman
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod
from typing import Any


class BaseFeature(ABC):
    """
    Base class for all feature engineering modules.

    Every feature module receives the storage manager,
    retrieves the data it needs, and returns a flat
    dictionary of numerical features.
    """

    name = "base"

    def __init__(self, storage):

        self.storage = storage

    # --------------------------------------------------

    @abstractmethod
    async def transform(self) -> dict[str, Any]:
        """
        Generate model-ready features.

        Returns
        -------
        dict
            Flat dictionary of engineered features.
        """
        raise NotImplementedError