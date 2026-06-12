"""
order_manager.py
----------------
Core business logic. Places MARKET and LIMIT orders on Binance Futures.

Why this exists:
  - All order-placing logic lives here — nowhere else.
  - Accepts already-validated inputs (validator's job is done by now).
  - Handles Binance API exceptions and wraps them in BinanceClientError
    with useful context.
  - Returns a clean summary dict instead of the raw Binance response
    (which is a deeply nested JSON blob with 30+ fields you don't need).
"""

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.exceptions import BinanceClientError
from bot.logger import get_logger

logger = get_logger()


def _format_order_response(response: dict) -> dict:
    """
    Extracts the most useful fields from Binance's raw order response.

    Binance returns 30+ fields. This pulls out what actually matters
    for confirmation and logging.

    Args:
        response: Raw response dict from python-binance.

    Returns:
        Clean summary dict with key order details.
    """
    return {
        "order_id":    response.get("orderId"),
        "symbol":      response.get("symbol"),
        "side":        response.get("side"),
        "type":        response.get("type"),
        "status":      response.get("status"),
        "quantity":    response.get("origQty"),
        "price":       response.get("price"),
        "avg_price":   response.get("avgPrice"),
        "time":        response.get("updateTime"),
    }


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> dict:
    """
    Places a MARKET or LIMIT order on Binance Futures.

    Args:
        client:     Authenticated Binance client from client.py.
        symbol:     Trading pair, e.g. 'BTCUSDT'.
        side:       'BUY' or 'SELL'.
        order_type: 'MARKET' or 'LIMIT'.
        quantity:   Order quantity.
        price:      Required for LIMIT orders, ignored for MARKET.

    Returns:
        Formatted order summary dict.

    Raises:
        BinanceClientError: If the API rejects the order or a network
                            error occurs.
    """
    logger.info(
        f"Placing {order_type} {side} order | "
        f"Symbol: {symbol} | Qty: {quantity}"
        + (f" | Price: {price}" if price else "")
    )

    try:
        if order_type == "MARKET":
            response = client.futures_create_order(
                symbol=symbol,
                side=side,
                type=order_type,
                quantity=quantity,
            )

        elif order_type == "LIMIT":
            # LIMIT orders require timeInForce.
            # GTC = Good Till Cancelled (most common; order stays open
            # until filled or manually cancelled).
            response = client.futures_create_order(
                symbol=symbol,
                side=side,
                type=order_type,
                timeInForce="GTC",
                quantity=quantity,
                price=price,
            )

        else:
            # Should never reach here — validator catches this upstream.
            # Defensive check for safety.
            raise BinanceClientError(f"Unsupported order type: {order_type}")

        summary = _format_order_response(response)

        logger.info(
            f"Order placed successfully | "
            f"Order ID: {summary['order_id']} | "
            f"Status: {summary['status']}"
        )

        return summary

    except BinanceOrderException as e:
        # Order-specific rejection (e.g. insufficient balance,
        # invalid quantity precision, symbol not tradeable)
        logger.error(
            f"Order rejected by Binance | "
            f"Code: {e.code} | Message: {e.message}"
        )
        raise BinanceClientError(
            f"Order rejected: {e.message} (code: {e.code})"
        ) from e

    except BinanceAPIException as e:
        # Broader API errors (auth, rate limits, server errors)
        logger.error(
            f"Binance API error during order placement | "
            f"Code: {e.code} | Message: {e.message}"
        )
        raise BinanceClientError(
            f"API error: {e.message} (code: {e.code})"
        ) from e

    except Exception as e:
        # Network failures, timeouts, unexpected errors
        logger.error(f"Unexpected error placing order: {e}")
        raise BinanceClientError(
            f"Unexpected error placing order: {e}"
        ) from e
