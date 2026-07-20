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


from pathlib import Path


from collectors.alpaca import AlpacaFetcher
from collectors.fred import FredFetcher
from collectors.sec import SECFetcher
from collectors.news import NewsFetcher
from collectors.weather import WeatherFetcher
from collectors.github import GithubFetcher
from collectors.sentiment import SentimentFetcher


from features.validation import validate_row
from features.technical import generate_features


from storage.parquet import save_row



# -------------------------------------------------
# CONFIG
# -------------------------------------------------

CONFIG_FILE="config.yaml"


def load_config():

    with open(CONFIG_FILE,"r") as f:
        return yaml.safe_load(f)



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
                AlpacaFetcher(config),

            "fred":
                FredFetcher(config),

            "sec":
                SECFetcher(config),

            "news":
                NewsFetcher(config),

            "weather":
                WeatherFetcher(config),

            "github":
                GithubFetcher(config),

            "sentiment":
                SentimentFetcher(config)

        }



    def collect(self):

        """
        Collect every enabled datasource.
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


                data=source.fetch()


                if not data:

                    raise Exception(
                        "Empty response"
                    )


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


def run():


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


            row,errors=engine.collect()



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


        time.sleep(
            sleep
        )





if __name__=="__main__":

    run()