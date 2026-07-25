"""
collectors/news.py

News articles collector.

Collects recent news articles from NewsAPI for market-related queries.

Author: Milo Norman
"""

from __future__ import annotations

import urllib.parse

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class NewsCollector(BaseCollector):
    """Collect recent news articles from NewsAPI."""

    name = "news"

    BASE_URL = "https://newsapi.org/v2/everything"

    # --------------------------------------------------

    @property
    def api_key(self):

        return self.config.get("collectors", {}).get("news", {}).get("api_key")

    # --------------------------------------------------

    @property
    def query(self):

        return self.config.get("collectors", {}).get("news", {}).get(

            "query",

            "stock market",

        )

    # --------------------------------------------------

    @property
    def page_size(self):

        return self.config.get("collectors", {}).get("news", {}).get(

            "page_size",

            50,

        )

    # --------------------------------------------------

    async def fetch(self):

        articles = await self._get_articles()

        features = {

            "news_count": len(articles),

            "news_articles": articles,

        }

        metadata = {

            "query": self.query,

            "page_size": self.page_size,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _get_articles(self):

        params = {

            "q": self.query,

            "language": "en",

            "sortBy": "publishedAt",

            "pageSize": self.page_size,

            "apiKey": self.api_key,

        }

        query_string = urllib.parse.urlencode(params)

        url = f"{self.BASE_URL}?{query_string}"

        response = self.get_json(url)

        articles = response.get("articles", [])

        return articles