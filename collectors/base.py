"""
collectors/base.py

Base collector for Quant Engine v4
"""

from __future__ import annotations

import abc
import hashlib
import json
import logging
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


logger = logging.getLogger("QuantEngine")


class BaseCollector(abc.ABC):
    """
    Base class inherited by every collector.
    """

    CACHE_DIR = Path(".cache")

    def __init__(self, config: Dict[str, Any]):

        self.config = config

        self.session = self._create_session()

        self.CACHE_DIR.mkdir(exist_ok=True)

    # ------------------------------------------------------
    # Requests session
    # ------------------------------------------------------

    def _create_session(self):

        retry = Retry(
            total=5,
            connect=5,
            read=5,
            backoff_factor=2,
            status_forcelist=[
                429,
                500,
                502,
                503,
                504
            ],
            allowed_methods=["GET", "POST"],
            raise_on_status=False
        )

        adapter = HTTPAdapter(max_retries=retry)

        session = requests.Session()

        session.mount(
            "https://",
            adapter
        )

        session.mount(
            "http://",
            adapter
        )

        session.headers.update({

            "User-Agent":
                "QuantEngine/4.0"

        })

        return session

    # ------------------------------------------------------
    # Time
    # ------------------------------------------------------

    @staticmethod
    def utcnow():

        return datetime.now(
            timezone.utc
        )

    # ------------------------------------------------------
    # Sleep
    # ------------------------------------------------------

    @staticmethod
    def random_sleep(low=0.5, high=2.0):

        time.sleep(
            random.uniform(low, high)
        )

    # ------------------------------------------------------
    # HTTP GET
    # ------------------------------------------------------

    def get_json(
            self,
            url,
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

        print(response.status_code)
        #print(response.text)

        response.raise_for_status()

        return response.json()

    # ------------------------------------------------------
    # HTTP POST
    # ------------------------------------------------------

    def post_json(

            self,

            url,

            payload,

            headers=None

    ):

        response = self.session.post(

            url,

            json=payload,

            headers=headers,

            timeout=30

        )

        response.raise_for_status()

        return response.json()

    # ------------------------------------------------------
    # Cache filename
    # ------------------------------------------------------

    def cache_file(

            self,

            key: str

    ) -> Path:

        digest = hashlib.sha256(

            key.encode()

        ).hexdigest()

        return self.CACHE_DIR / f"{digest}.json"

    # ------------------------------------------------------
    # Read cache
    # ------------------------------------------------------

    def load_cache(

            self,

            key: str,

            max_age_seconds: int

    ) -> Optional[Dict]:

        file = self.cache_file(key)

        if not file.exists():

            return None

        age = (

            time.time()

            -

            file.stat().st_mtime

        )

        if age > max_age_seconds:

            return None

        try:

            with open(file, "r") as f:

                return json.load(f)

        except Exception:

            return None

    # ------------------------------------------------------
    # Write cache
    # ------------------------------------------------------

    def save_cache(

            self,

            key,

            data

    ):

        file = self.cache_file(key)

        with open(file, "w") as f:

            json.dump(

                data,

                f,

                indent=2

            )

    # ------------------------------------------------------
    # Logging
    # ------------------------------------------------------

    def log(self, message):

        logger.info(

            f"[{self.__class__.__name__}] {message}"

        )

    def warn(self, message):

        logger.warning(

            f"[{self.__class__.__name__}] {message}"

        )

    def error(self, message):

        logger.error(

            f"[{self.__class__.__name__}] {message}"

        )

    # ------------------------------------------------------
    # Safe fetch wrapper
    # ------------------------------------------------------

    def collect(self):

        try:

            start = time.time()

            data = self.fetch()

            elapsed = time.time() - start

            self.log(

                f"{len(data)} features collected "

                f"in {elapsed:.2f}s"

            )

            return data

        except Exception as e:

            self.error(str(e))

            return {}

    # ------------------------------------------------------
    # Abstract method
    # ------------------------------------------------------

    @abc.abstractmethod
    def fetch(self) -> Dict[str, Any]:
        """
        Every collector must implement this.
        """
        raise NotImplementedError