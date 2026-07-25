"""
collectors/rss.py

RSS news collector.

Collects articles from configured RSS feeds for use in
sentiment analysis and feature engineering.

Author: Milo Norman
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class RSSCollector(BaseCollector):

    name = "rss"

    # --------------------------------------------------

    @property
    def feeds(self):

        return self.config.get("collectors", {}).get(

            "rss", {}

        ).get(

            "feeds",

            [

                "https://feeds.finance.yahoo.com/rss/2.0/headline",

                "https://www.cnbc.com/id/100003114/device/rss/rss.html",

                "https://feeds.marketwatch.com/marketwatch/topstories/",

            ],

        )

    # --------------------------------------------------

    @property
    def max_articles(self):

        return self.config.get("collectors", {}).get(

            "rss", {}

        ).get(

            "max_articles",

            20,

        )

    # --------------------------------------------------

    async def fetch(self):

        articles = []

        metadata = {

            "feeds": [],

        }

        for feed in self.feeds:

            try:

                parsed = await self._download_feed(feed)

            except Exception:

                self.logger.exception(

                    "Failed to download RSS feed: %s",

                    feed,

                )

                continue

            metadata["feeds"].append(feed)

            articles.extend(parsed)

        articles = articles[: self.max_articles]

        features = {

            "rss_article_count": len(articles),

            "rss_articles": articles,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _download_feed(

        self,

        url: str,

    ):

        response = self.session.get(url, timeout=20)

        response.raise_for_status()

        root = ET.fromstring(response.text)

        articles = []

        for item in root.findall(".//item"):

            article = {

                "title": self._text(item, "title"),

                "link": self._text(item, "link"),

                "published": self._text(

                    item,

                    "pubDate",

                ),

                "description": self._text(

                    item,

                    "description",

                ),

            }

            articles.append(article)

        return articles

    # --------------------------------------------------

    @staticmethod
    def _text(

        parent,

        tag,

    ):

        element = parent.find(tag)

        if element is None:

            return None

        return element.text