"""
collectors/trends.py

Google Trends collector.

Collects search interest for configured keywords.

Author: Milo Norman
"""

from __future__ import annotations

from pytrends.request import TrendReq

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class TrendsCollector(BaseCollector):

    name = "trends"

    # --------------------------------------------------

    @property
    def keywords(self):

        return self.config.get("collectors", {}).get(

            "trends", {}

        ).get(

            "keywords",

            [

                "inflation",

                "recession",

                "bitcoin",

                "artificial intelligence",

            ],

        )

    # --------------------------------------------------

    @property
    def timeframe(self):

        return self.config.get("collectors", {}).get(

            "trends", {}

        ).get(

            "timeframe",

            "now 7-d",

        )

    # --------------------------------------------------

    @property
    def geo(self):

        return self.config.get("collectors", {}).get(

            "trends", {}

        ).get(

            "geo",

            "",

        )

    # --------------------------------------------------

    async def fetch(self):

        trends = TrendReq()

        features = {}

        metadata = {}

        for keyword in self.keywords:

            score = self._interest(

                trends,

                keyword,

            )

            if score is None:

                continue

            key = (

                keyword

                .lower()

                .replace(" ", "_")

            )

            features[f"{key}_trend"] = score

            metadata[key] = {

                "timeframe": self.timeframe,

                "geo": self.geo,

            }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    def _interest(

        self,

        trends: TrendReq,

        keyword: str,

    ):

        trends.build_payload(

            [keyword],

            timeframe=self.timeframe,

            geo=self.geo,

        )

        dataframe = trends.interest_over_time()

        if dataframe.empty:

            return None

        return int(

            dataframe[keyword].iloc[-1]

        )