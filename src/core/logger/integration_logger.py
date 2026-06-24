"""Dedicated logger for integration / shadow pipeline runs.

Writes to `logs/integration/<run_hash>_<timestamp>.log` (separate from
`logs/YYYY/MM/YYYYMMDD.log` consumed by `check_errors.py`). Does NOT propagate
to the root `DataReplicator` logger, so:
- no live Telegram alerts
- no pollution of the daily error sweep
"""

import logging
import os
from datetime import datetime


def get_integration_logger(run_hash: str) -> logging.Logger:
    log_dir = os.path.join("logs", "integration")
    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(log_dir, f"shadow_{run_hash}_{timestamp}.log")

    logger = logging.getLogger(f"integration.{run_hash}")
    logger.propagate = False
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    sh = logging.StreamHandler()
    sh.setLevel(logging.INFO)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    logger.info(f"integration log opened at {log_path}")
    return logger
