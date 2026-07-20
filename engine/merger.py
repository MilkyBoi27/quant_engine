"""
engine/merger.py
"""

from __future__ import annotations


class ResultMerger:

    """
    Combines CollectorResults.
    """

    def merge(
        self,
        results,
    ):

        merged = {}

        failures = []

        for result in results:

            if isinstance(
                result,
                Exception,
            ):

                failures.append(result)

                continue

            merged.update(
                result.features
            )

        return merged, failures