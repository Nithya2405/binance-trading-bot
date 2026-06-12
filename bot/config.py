"""
config.py
---------
Central configuration module. Loads environment variables from .env
and exposes them as typed constants used across the entire project.

Why this exists:
  - All configuration lives in ONE place. Change a value here, it
    changes everywhere. No hunting through files.
  - Validates required secrets at startup, not at runtime mid-order.
  - Keeps os.getenv() calls out of business logic modules.
"""

import os
from dotenv import load_dotenv

# Load .env file into os.environ at import time
load_dotenv()


def _require_env(key: str) -> str:
    """
    Fetch a required environment variable.
    Raises a clear error at startup if it's missing,
    rather than a cryptic KeyError later.
    """
    value = os.getenv(key)
    if not value:
        raise EnvironmentError(
            f"Required environment variable '{key}' is not set. "
            f"Copy .env.example to .env and fill in your credentials."
        )
    return value


# ── Binance API Credentials ──────────────────────────────────────────────────
API_KEY: str = _require_env("BINANCE_API_KEY")
API_SECRET: str = _require_env("BINANCE_API_SECRET")

# ── Testnet Toggle ───────────────────────────────────────────────────────────
# Reads "true"/"false" string from .env, converts to bool.
# Defaults to True so you can't accidentally trade live by forgetting to set it.
USE_TESTNET: bool = os.getenv("USE_TESTNET", "true").lower() == "true"

# ── Order Constants ──────────────────────────────────────────────────────────
# Valid values accepted by the Binance Futures API
VALID_SIDES: tuple = ("BUY", "SELL")
VALID_ORDER_TYPES: tuple = ("MARKET", "LIMIT")

# ── Logging ──────────────────────────────────────────────────────────────────
LOG_DIR: str = "logs"
LOG_FILE: str = "trading_bot.log"
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
