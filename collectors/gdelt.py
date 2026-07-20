"""
collectors/gdelt.py

GDELT news collector.

Queries the GDELT DOC 2.0 API for recent news articles
matching configured search terms.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.result import CollectorResult


class GDELTCollector(BaseCollector):

    name = "gdelt"

    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"

    # --------------------------------------------------

    @property
    def queries(self):

        return self.collector_config.get(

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

        return self.collector_config.get(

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

        response = await self.client.get(

            self.BASE_URL,

            params={

                "query": query,

                "mode": "ArtList",

                "format": "json",

                "maxrecords": self.max_articles,

                "sort": "DateDesc",

            },

        )

        response.raise_for_status()

        payload = response.json()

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