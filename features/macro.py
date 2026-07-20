"""
features/macro.py

Macroeconomic feature engineering.

Generates macroeconomic features from stored
FRED collector data.

Author: Milo Norman
"""

from __future__ import annotations

import json

from features.base import BaseFeature


class MacroFeature(BaseFeature):

    name = "macro"

    # --------------------------------------------------

    async def transform(self):

        rows = await self.storage.load("fred")

        if not rows:

            return {}

        latest = json.loads(rows[0][4])

        features = {}

        # --------------------------------------------------
        # Pass through raw values
        # --------------------------------------------------

        for key, value in latest.items():

            if isinstance(

                value,

                (int, float),

            ):

                features[key] = value

        # --------------------------------------------------
        # Yield curve
        # --------------------------------------------------

        ten_year = latest.get(

            "treasury_10y"

        )

        two_year = latest.get(

            "treasury_2y"

        )

        if (

            ten_year is not None

            and

            two_year is not None

        ):

            features["yield_curve"] = (

                ten_year

                -

                two_year

            )

        # --------------------------------------------------
        # Approximate real interest rate
        # --------------------------------------------------

        fed_rate = latest.get(

            "fed_funds_rate"

        )

        cpi = latest.get(

            "cpi"

        )

        if (

            fed_rate is not None

            and

            cpi is not None

        ):

            features["real_rate"] = (

                fed_rate

                -

                cpi

            )

        return features