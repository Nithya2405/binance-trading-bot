"""
client.py
---------
Thin wrapper around the python-binance Client for Futures Testnet.

Why this exists:
  - Isolates the third-party dependency (python-binance) to one file.
    If the library changes its API, you fix it here — not across 5 files.
  - Handles connection-level errors (auth failures, network issues)
    separately from order-level errors.
  - Returns the client instance for use by order_manager.
"""

from binance.client import Client
from binance.exceptions import BinanceAPIException

from bot.config import API_KEY, API_SECRET, USE_TESTNET
from bot.exceptions import BinanceClientError
from bot.logger import get_logger

logger = get_logger()


def create_client() -> Client:
    """
    Creates and validates a Binance Futures client connection.

    For testnet: uses testnet=True flag in python-binance which
    automatically points to testnet.binancefuture.com endpoints.

    Returns:
        Authenticated binance.Client instance.

    Raises:
        BinanceClientError: If authentication fails or connection cannot
                            be established.
    """
    env_label = "TESTNET" if USE_TESTNET else "LIVE"
    logger.info(f"Initialising Binance Futures client [{env_label}]")

    try:
        client = Client(
            api_key=API_KEY,
            api_secret=API_SECRET,
            testnet=USE_TESTNET,
        )

        # Ping the API to confirm connectivity and valid credentials.
        # This gives a clear error at startup rather than on the first order.
        client.futures_ping()
        logger.info("Binance API connection established successfully.")
        return client

    except BinanceAPIException as e:
        logger.error(f"Binance API authentication failed: {e.message} (code: {e.code})")
        raise BinanceClientError(
            f"Failed to connect to Binance API: {e.message}"
        ) from e

    except Exception as e:
        logger.error(f"Unexpected error creating Binance client: {e}")
        raise BinanceClientError(
            f"Unexpected connection error: {e}"
        ) from e
