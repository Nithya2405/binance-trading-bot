"""
logger.py
---------
Configures and returns a production-quality logger with:
  - Console output (for real-time feedback)
  - Rotating file output (for persistent audit trail)
  - Consistent timestamp + level + module format

Why this exists:
  - print() is not logging. It has no timestamps, no levels, no file output.
  - A trading bot MUST have an audit trail. If an order fails at 2am,
    you need to know exactly what happened and when.
  - Rotating file handler prevents logs from eating your disk.
  - One setup function → one logger used everywhere via get_logger().
"""

import logging
import os
from logging.handlers import RotatingFileHandler

from bot.config import LOG_DIR, LOG_FILE, LOG_LEVEL


def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Creates and configures the application logger.

    Args:
        name: Logger name, appears in every log line.

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Guard: if handlers already attached, don't add duplicates.
    # This matters if setup_logger() is accidentally called twice.
    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    # ── Log Format ───────────────────────────────────────────────────────────
    # Example output:
    #   2024-01-15 14:32:01,234 | INFO     | trading_bot | Order placed: BTCUSDT BUY 0.001
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── Console Handler ──────────────────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)

    # ── File Handler (Rotating) ──────────────────────────────────────────────
    # maxBytes=5MB, backupCount=3 → keeps last 3 rotated files, max ~20MB total
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, LOG_FILE)

    file_handler = RotatingFileHandler(
        filename=log_path,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Returns the configured logger. Call this in every module instead
    of creating a new logger each time.

    Usage:
        from bot.logger import get_logger
        logger = get_logger()
        logger.info("Order placed")
    """
    return logging.getLogger(name)
