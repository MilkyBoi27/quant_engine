"""
features/sentiment.py

Sentiment feature engineering.

Generates higher-level sentiment features from
the sentiment collector output.

Author: Milo Norman
"""

from __future__ import annotations

import json

from features.base import BaseFeature


class SentimentFeature(BaseFeature):

    name = "sentiment"

    # --------------------------------------------------

    async def transform(self):

        rows = await self.storage.load("sentiment")

        if not rows:

            return {}

        latest = json.loads(rows[0][4])

        features = {}

        average = latest.get(
            "sentiment_average",
            0.0,
        )

        positive = latest.get(
            "positive_articles",
            0,
        )

        neutral = latest.get(
            "neutral_articles",
            0,
        )

        negative = latest.get(
            "negative_articles",
            0,
        )

        total = (

            positive

            +

            neutral

            +

            negative

        )

        features["sentiment_average"] = average

        features["positive_articles"] = positive
        features["neutral_articles"] = neutral
        features["negative_articles"] = negative

        if total > 0:

            features["positive_ratio"] = (

                positive / total

            )

            features["neutral_ratio"] = (

                neutral / total

            )

            features["negative_ratio"] = (

                negative / total

            )

            features["sentiment_balance"] = (

                positive

                -

                negative

            ) / total

        else:

            features["positive_ratio"] = 0.0
            features["neutral_ratio"] = 0.0
            features["negative_ratio"] = 0.0
            features["sentiment_balance"] = 0.0

        return features