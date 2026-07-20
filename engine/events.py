"""
engine/events.py

Simple event bus for Quant Engine.

Author: Milo Norman
"""

from __future__ import annotations

from collections import defaultdict
from typing import Callable


class EventBus:

    def __init__(self):

        self._listeners = defaultdict(list)

    # ---------------------------------------------------------

    def subscribe(

        self,

        event: str,

        callback: Callable,

    ):

        self._listeners[event].append(

            callback

        )

    # ---------------------------------------------------------

    def unsubscribe(

        self,

        event: str,

        callback: Callable,

    ):

        if callback in self._listeners[event]:

            self._listeners[event].remove(

                callback

            )

    # ---------------------------------------------------------

    async def publish(

        self,

        event: str,

        payload=None,

    ):

        listeners = self._listeners.get(

            event,

            [],

        )

        for callback in listeners:

            await callback(

                payload

            )

    # ---------------------------------------------------------

    def registered_events(self):

        return list(

            self._listeners.keys()

        )

    # ---------------------------------------------------------

    def listener_count(

        self,

        event: str,

    ):

        return len(

            self._listeners.get(

                event,

                [],

            )

        )