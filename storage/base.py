"""
storage/base.py

Base storage backend.
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod


class BaseStorage(ABC):

    @abstractmethod
    async def connect(self):
        ...

    @abstractmethod
    async def close(self):
        ...

    @abstractmethod
    async def save(self, result):
        ...

    @abstractmethod
    async def load(self, source=None):
        ...