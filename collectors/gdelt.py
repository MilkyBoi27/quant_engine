"""
collectors/gdelt.py

GDELT news collector.

Queries the GDELT DOC 2.0 API for recent news articles
matching configured search terms.

Author: Milo Norman
"""

from __future__ import annotations

import urllib.parse

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class GDELTCollector(BaseCollector):

    name = "gdelt"

    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"

    # --------------------------------------------------

    @property
    def queries(self):

        return self.config.get("collectors", {}).get(

            "gdelt", {}

        ).get(

            "queries",

            [

                "stock market",

                "federal reserve",

                "artificial intelligence",

            ],

        )

    # --------------------------------------------------

    @property
    def max_articles(self):

        return self.config.get("collectors", {}).get(

            "gdelt", {}

        ).get(

            "max_articles",

            25,

        )

    # --------------------------------------------------

    async def fetch(self):

        articles = []

        metadata = {}

        for query in self.queries:

            results = await self._search(query)

            metadata[query] = len(results)

            articles.extend(results)

        articles = articles[: self.max_articles]

        features = {

            "gdelt_article_count": len(articles),

            "gdelt_articles": articles,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _search(

        self,

        query: str,

    ):

        params = {

            "query": query,

            "mode": "ArtList",

            "format": "json",

            "maxrecords": self.max_articles,

            "sort": "DateDesc",

        }

        url = f"{self.BASE_URL}?{urllib.parse.urlencode(params)}"

        payload = self.get_json(url)

        articles = []

        for article in payload.get(

            "articles",

            [],

        ):

            articles.append(

                {

                    "query": query,

                    "title": article.get("title"),

                    "url": article.get("url"),

                    "domain": article.get("domain"),

                    "language": article.get("language"),

                    "source_country": article.get("sourcecountry"),

                    "published": article.get("seendate"),

                    "social_image": article.get("socialimage"),

                }

            )

        return articles