"""
features/news.py

News feature engineering.

Generates simple quantitative features from
RSS and GDELT collector data.

Author: Milo Norman
"""

from __future__ import annotations

import json

from features.base import BaseFeature


class NewsFeature(BaseFeature):

    name = "news"

    # --------------------------------------------------

    async def transform(self):

        features = {}

        rss_rows = await self.storage.load("rss")
        gdelt_rows = await self.storage.load("gdelt")

        # --------------------------------------------------
        # RSS
        # --------------------------------------------------

        if rss_rows:

            rss = json.loads(rss_rows[0][4])

            articles = rss.get(

                "rss_articles",

                [],

            )

            features.update(

                self._summarise(

                    articles,

                    "rss",

                )

            )

        # --------------------------------------------------
        # GDELT
        # --------------------------------------------------

        if gdelt_rows:

            gdelt = json.loads(gdelt_rows[0][4])

            articles = gdelt.get(

                "gdelt_articles",

                [],

            )

            features.update(

                self._summarise(

                    articles,

                    "gdelt",

                )

            )

        return features

    # --------------------------------------------------

    def _summarise(

        self,

        articles,

        prefix,

    ):

        domains = set()

        languages = set()

        titles = set()

        for article in articles:

            if article.get("domain"):

                domains.add(

                    article["domain"]

                )

            if article.get("language"):

                languages.add(

                    article["language"]

                )

            if article.get("title"):

                titles.add(

                    article["title"]

                )

        return {

            f"{prefix}_article_count": len(articles),

            f"{prefix}_unique_domains": len(domains),

            f"{prefix}_languages": len(languages),

            f"{prefix}_unique_titles": len(titles),

        }