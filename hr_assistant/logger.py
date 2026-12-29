import logging
import os
from datetime import datetime

LOGS_DIR = "logs"
os.makedirs(LOGS_DIR, exist_ok=True)

# one log file per run , named with the time the run started

run_started_at = datetime.now()

day_directory = run_started_at.strftime("%Y-%m-%d")
timestamp = run_started_at.strftime("%H-%M-%S")

RUN_LOG_DIR = os.path.join(LOGS_DIR, day_directory)
os.makedirs(RUN_LOG_DIR, exist_ok=True)

RUN_LOG_FILE = os.path.join(RUN_LOG_DIR, f"run_{timestamp}.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(RUN_LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
