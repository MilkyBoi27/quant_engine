#!/usr/bin/env python3

"""
Quant Engine v4

Real-time multi-source financial data collector.

Features:
- Alpaca market data
- Macro data
- SEC intelligence
- News sentiment
- Weather
- GitHub activity
- Alternative data

Rules:
- UTC timestamps only
- No incomplete datapoints saved
- Atomic writes
- Crash safe
- Adaptive collection frequency
"""


import os
import sys
import time
import yaml
import logging
import datetime
import traceback
import asyncio


from pathlib import Path

from dotenv import load_dotenv

from collectors.alpaca import AlpacaCollector
from collectors.fred import FredCollector
from collectors.sec import SECCollector
from collectors.news import NewsCollector
from collectors.weather import WeatherCollector
from collectors.github import GitHubCollector
from collectors.sentiment import SentimentCollector


from features.validation import validate_row
from features.technical import generate_features


from storage.parquet import save_row



# -------------------------------------------------
# CONFIG
# -------------------------------------------------

CONFIG_FILE = "config.yaml"

load_dotenv()


import re


def _resolve_env(obj):
    """
    Recursively replace ${ENV_VAR} placeholders in config.yaml
    with values loaded from the .env file.
    """

    if isinstance(obj, dict):
        return {
            k: _resolve_env(v)
            for k, v in obj.items()
        }

    if isinstance(obj, list):
        return [
            _resolve_env(v)
            for v in obj
        ]

    if isinstance(obj, str):

        pattern = re.compile(r"\$\{([^}]+)\}")

        def replace(match):

            env_name = match.group(1)

            value = os.getenv(env_name)

            if value is None:
                raise RuntimeError(
                    f"Missing environment variable: {env_name}"
                )

            return value

        return pattern.sub(replace, obj)

    return obj


def load_config():

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:

        config = yaml.safe_load(f)

    return _resolve_env(config)

def get_json(
    self,
    url: str,
    headers=None,
    params=None,
    timeout=20,
):

    response = self.session.get(
        url,
        headers=headers,
        params=params,
        timeout=timeout,
    )

    response.raise_for_status()

    return response.json()
# -------------------------------------------------
# LOGGING
# -------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format=
    "%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            "quant_engine.log"
        ),
        logging.StreamHandler()
    ]
)


logger=logging.getLogger(
    "QuantEngine"
)



# -------------------------------------------------
# SOURCE MANAGER
# -------------------------------------------------

class DataEngine:


    def __init__(self,config):

        self.config=config


        self.sources={

            "alpaca":
                AlpacaCollector(config),

            "fred":
                FredCollector(config),

            "sec":
                SECCollector(config),

            "news":
                NewsCollector(config),

            "weather":
                WeatherCollector(config),

            "github":
                GitHubCollector(config),

            "sentiment":
                SentimentCollector(config)

        }



    async def collect(self):

        """
        Collect every enabled datasource (async).
        """

        row={}


        row["timestamp"] = (
            datetime.datetime
            .now(
                datetime.timezone.utc
            )
        )


        errors=[]


        for name,source in self.sources.items():

            try:

                logger.info(
                    f"Fetching {name}"
                )


                data=await source.fetch()


                if not data:

                    raise Exception(
                        "Empty response"
                    )


                if hasattr(data, 'features'):
                    row.update(data.features)
                else:
                    row.update(data)


            except Exception as e:

                logger.error(
                    f"{name} failed: {e}"
                )

                errors.append(name)



        return row,errors




# -------------------------------------------------
# MAIN LOOP
# -------------------------------------------------


async def run_async():


    logger.info(
        "Starting Quant Engine v4"
    )


    if not Path(CONFIG_FILE).exists():

        logger.error(
            "Missing config.yaml"
        )

        sys.exit(1)



    config=load_config()


    engine=DataEngine(config)



    interval=config.get(
        "engine",
        {}
    ).get(
        "interval_seconds",
        60
    )


    required_sources=config.get(
        "engine",
        {}
    ).get(
        "required_sources",
        [
            "alpaca",
            "fred",
            "news"
        ]
    )


    while True:


        start=time.time()


        try:


            logger.info(
                "Collecting datapoint"
            )


            row,errors=await engine.collect()



            # ---------------------------------
            # DATA COMPLETENESS CHECK
            # ---------------------------------

            missing=[
                x for x in required_sources
                if x in errors
            ]


            if missing:


                logger.warning(
                    f"Discarded datapoint. Missing: {missing}"
                )


            else:


                # Technical indicators
                row.update(
                    generate_features(row)
                )



                if validate_row(row):


                    save_row(row)


                    logger.info(
                        "Saved datapoint"
                    )


                else:

                    logger.warning(
                        "Validation failed"
                    )



        except Exception:

            logger.error(
                traceback.format_exc()
            )



        # ---------------------------------
        # KEEP EXACT INTERVAL
        # ---------------------------------

        elapsed=time.time()-start


        sleep=max(
            0,
            interval-elapsed
        )


        logger.info(
            f"Sleeping {sleep:.1f}s"
        )


        await asyncio.sleep(
            sleep
        )


def run():
    """
    Entry point - runs async event loop.
    """
    try:
        asyncio.run(run_async())
    except KeyboardInterrupt:
        logger.info("Shutting down gracefully")
        sys.exit(0)





if __name__=="__main__":

    run()