from pathlib import Path
import yaml

CONFIG_FILE = Path("config.yaml")


def load_config():

    with open(CONFIG_FILE) as f:

        return yaml.safe_load(f)