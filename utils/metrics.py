"""
utils/metrics.py

Simple in-memory metrics collection.

Tracks:

- Request counts
- Failures
- Cache hits
- Cache misses
- Latencies
- Collector runtimes
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from time import perf_counter


class Metrics:

    def __init__(self):

        self.counters = defaultdict(int)

        self.latencies = defaultdict(list)

    # --------------------------

    def increment(self, name: str, value: int = 1):

        self.counters[name] += value

    # --------------------------

    def record_latency(

        self,

        name: str,

        seconds: float

    ):

        self.latencies[name].append(seconds)

    # --------------------------

    def timer(self):

        return perf_counter()

    # --------------------------

    def stop_timer(

        self,

        name: str,

        start_time: float

    ):

        elapsed = perf_counter() - start_time

        self.record_latency(name, elapsed)

        return elapsed

    # --------------------------

    def summary(self):

        report = {}

        for key, value in self.counters.items():

            report[key] = value

        for key, values in self.latencies.items():

            if not values:
                continue

            report[f"{key}_mean_ms"] = (
                statistics.mean(values) * 1000
            )

            report[f"{key}_max_ms"] = (
                max(values) * 1000
            )

            report[f"{key}_min_ms"] = (
                min(values) * 1000
            )

        return report

    # --------------------------

    def reset(self):

        self.counters.clear()

        self.latencies.clear()


metrics = Metrics()