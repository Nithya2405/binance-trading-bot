"""
exceptions.py
-------------
Custom exception classes for the trading bot.

Why this exists:
  - Generic exceptions (ValueError, Exception) give no context about
    *where* or *why* something failed.
  - Custom exceptions let you catch specific failure types separately:
      except OrderValidationError → user input problem
      except BinanceClientError   → API/network problem
  - They make logs and error messages far more readable.
  - Interviewers notice when you define custom exceptions. It signals
    you think about error handling as a design concern, not an afterthought.
"""


class TradingBotError(Exception):
    """
    Base exception for all trading bot errors.
    Catching this catches any bot-specific error.
    Never raised directly — always use a subclass.
    """
    pass


class OrderValidationError(TradingBotError):
    """
    Raised when user-supplied input fails validation.

    Examples:
      - Symbol is empty
      - Side is not BUY or SELL
      - Quantity is zero or negative
      - LIMIT order missing price
    """
    pass


class BinanceClientError(TradingBotError):
    """
    Raised when the Binance API returns an error
    or a network-level failure occurs.

    Examples:
      - Invalid API key (401)
      - Symbol not found on exchange
      - Network timeout
      - Binance server error (5xx)
    """
    pass
