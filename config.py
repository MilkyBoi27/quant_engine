from pathlib import Path
from config import CONFIG
import yaml


CONFIG_PATH = Path(__file__).parent / "config.yaml"
key = CONFIG["api"]["alpha_vantage"]["api_key"]

with open(CONFIG_PATH, "r") as file:
    CONFIG = yaml.safe_load(file)