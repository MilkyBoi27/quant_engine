from pathlib import Path
import os
import yaml
from dotenv import load_dotenv

load_dotenv()

CONFIG_PATH = Path(__file__).parent / "config.yaml"

with open(CONFIG_PATH, "r") as file:
    CONFIG = yaml.safe_load(file)

CONFIG["api"]["alpha_vantage"]["api_key"] = os.getenv("ALPHA_VANTAGE_API_KEY")
CONFIG["api"]["alpaca"]["api_key"] = os.getenv("ALPACA_API_KEY")
CONFIG["api"]["alpaca"]["secret_key"] = os.getenv("ALPACA_SECRET_KEY")
CONFIG["api"]["alpaca"]["base_url"] = os.getenv("ALPACA_BASE_URL")
CONFIG["api"]["fred"]["api_key"] = os.getenv("FRED_API_KEY")
CONFIG["api"]["newsapi"]["api_key"] = os.getenv("NEWS_API_KEY")
CONFIG["api"]["finnhub"]["api_key"] = os.getenv("FINNHUB_API_KEY")