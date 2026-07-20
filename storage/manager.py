"""
storage/manager.py
"""

from storage.sqlite import SQLiteStorage


class StorageManager:

    def __init__(self):

        self.backend = SQLiteStorage()

    async def connect(self):

        await self.backend.connect()

    async def close(self):

        await self.backend.close()

    async def save(self, result):

        await self.backend.save(result)

    async def load(self, source=None):

        return await self.backend.load(source)