"""
collectors/sec.py

SEC EDGAR collector.

Collects recent SEC filings for configured companies.

Author: Milo Norman
"""

from __future__ import annotations

from collectors.base import BaseCollector
from collectors.results import CollectorResult


class SECCollector(BaseCollector):

    name = "sec"

    BASE_URL = "https://data.sec.gov/submissions"

    # --------------------------------------------------

    @property
    def companies(self):

        return self.config.get("collectors", {}).get("sec", {}).get(

            "companies",

            {

                "AAPL": "0000320193",

                "MSFT": "0000789019",

                "NVDA": "0001045810",

            },

        )

    # --------------------------------------------------

    @property
    def user_agent(self):

        return self.config.get("collectors", {}).get("sec", {}).get("user_agent", "QuantEngine/1.0")

    # --------------------------------------------------

    async def fetch(self):

        articles = []

        metadata = {}

        for ticker, cik in self.companies.items():

            filings = await self._latest_filings(cik)

            metadata[ticker] = len(filings)

            articles.extend(filings)

        features = {

            "sec_filing_count": len(articles),

            "sec_filings": articles,

        }

        return CollectorResult.ok(

            source=self.name,

            features=features,

            metadata=metadata,

        )

    # --------------------------------------------------

    async def _latest_filings(

        self,

        cik: str,

    ):

        cik = str(cik).zfill(10)

        url = f"{self.BASE_URL}/CIK{cik}.json"

        headers = {

            "User-Agent": self.user_agent,

            "Accept": "application/json",

        }

        response = self.get_json(url, headers=headers)

        payload = response

        recent = payload["filings"]["recent"]

        filings = []

        count = len(recent["form"])

        for i in range(count):

            filings.append(

                {

                    "ticker": payload["tickers"][0],

                    "company": payload["name"],

                    "form": recent["form"][i],

                    "filing_date": recent["filingDate"][i],

                    "accession": recent["accessionNumber"][i],

                    "primary_document": recent["primaryDocument"][i],

                }

            )

        return filings