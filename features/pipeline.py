"""
features/pipeline.py

Feature engineering pipeline.

Runs every feature module and combines the results
into a single feature vector.

Author: Milo Norman
"""

from __future__ import annotations

import asyncio

from features.market import MarketFeature
from features.technical import TechnicalFeature
from features.macro import MacroFeature
from features.news import NewsFeature
from features.sentiment import SentimentFeature
from features.calendar import CalendarFeature
from features.crypto import CryptoFeature


class FeaturePipeline:

    def __init__(

        self,

        storage,

    ):

        self.storage = storage

        self.modules = [

            MarketFeature(storage),

            TechnicalFeature(storage),

            MacroFeature(storage),

            NewsFeature(storage),

            SentimentFeature(storage),

            CalendarFeature(storage),

            CryptoFeature(storage),

        ]

    # --------------------------------------------------

    async def run(self):

        """
        Run every feature module and combine
        their outputs into one feature vector.
        """

        results = await asyncio.gather(

            *[

                module.transform()

                for module in self.modules

            ]

        )

        features = {}

        for module, output in zip(

            self.modules,

            results,

        ):

            duplicates = (

                features.keys()

                &

                output.keys()

            )

            if duplicates:

                raise ValueError(

                    f"{module.name} produced duplicate feature names: "

                    f"{sorted(duplicates)}"

                )

            features.update(output)

        return features