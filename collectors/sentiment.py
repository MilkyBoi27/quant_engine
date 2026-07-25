"""
collectors/sentiment.py

Sentiment collector.

Computes sentiment scores for collected news articles.

Author: Milo Norman
"""

from __future__ import annotations

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class SentimentCollector(BaseCollector):

    name = "sentiment"

    # --------------------------------------------------

    def __init__(

        self,

        *args,

        **kwargs,

    ):

        super().__init__(

            *args,

            **kwargs,

        )

        self.analyzer = SentimentIntensityAnalyzer()

    # --------------------------------------------------

    async def fetch(self):

        """
        Placeholder.

        The engine should later inject
        RSS/GDELT articles here.

        For V1 this simply returns
        an empty sentiment snapshot.
        """

        return CollectorResult.ok(

            source=self.name,

            features={

                "sentiment_average": 0.0,

                "positive_articles": 0,

                "neutral_articles": 0,

                "negative_articles": 0,

            },

            metadata={

                "articles": [],

            },

        )

    # --------------------------------------------------

    def score(

        self,

        articles,

    ):

        sentiments = []

        positive = 0

        neutral = 0

        negative = 0

        scored = []

        for article in articles:

            text = " ".join(

                filter(

                    None,

                    [

                        article.get("title"),

                        article.get("description"),

                    ],

                )

            )

            result = self.analyzer.polarity_scores(

                text

            )

            compound = result["compound"]

            sentiments.append(compound)

            if compound >= 0.05:

                positive += 1

            elif compound <= -0.05:

                negative += 1

            else:

                neutral += 1

            scored.append(

                {

                    **article,

                    "sentiment": compound,

                }

            )

        average = (

            sum(sentiments) / len(sentiments)

            if sentiments

            else 0.0

        )

        return CollectorResult.ok(

            source=self.name,

            features={

                "sentiment_average": average,

                "positive_articles": positive,

                "neutral_articles": neutral,

                "negative_articles": negative,

            },

            metadata={

                "articles": scored,

            },

        )