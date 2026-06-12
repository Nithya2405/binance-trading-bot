"""
validator.py
------------
Validates all user-supplied CLI inputs before they reach the Binance API.

Why this exists:
  - The API will reject bad inputs anyway, but its error messages are
    cryptic JSON blobs. Validator gives clear, human-readable feedback.
  - Separation of concerns: business logic (order_manager) should not
    contain input-checking logic.
  - Testable in isolation — see tests/test_validator.py.
  - Fail fast: catch problems before making any network call.
"""

from bot.config import VALID_SIDES, VALID_ORDER_TYPES
from bot.exceptions import OrderValidationError


def validate_symbol(symbol: str) -> str:
    """
    Validates and normalises the trading symbol.

    Rules:
      - Must not be empty
      - Uppercased automatically (btcusdt → BTCUSDT)

    Args:
        symbol: Trading pair, e.g. 'BTCUSDT'

    Returns:
        Uppercased symbol string.

    Raises:
        OrderValidationError: If symbol is empty or whitespace.
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise OrderValidationError("Symbol cannot be empty. Example: BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    """
    Validates the order side.

    Rules:
      - Must be BUY or SELL (case-insensitive)

    Args:
        side: Order direction.

    Returns:
        Uppercased side string.

    Raises:
        OrderValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise OrderValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validates the order type.

    Rules:
      - Must be MARKET or LIMIT (case-insensitive)

    Args:
        order_type: Order type string.

    Returns:
        Uppercased order type string.

    Raises:
        OrderValidationError: If order type is not MARKET or LIMIT.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise OrderValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validates the order quantity.

    Rules:
      - Must be a valid positive number
      - Cannot be zero

    Args:
        quantity: Quantity as string from CLI input.

    Returns:
        Quantity as float.

    Raises:
        OrderValidationError: If quantity is not a positive number.
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise OrderValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number. Example: 0.001"
        )

    if qty <= 0:
        raise OrderValidationError(
            f"Quantity must be greater than zero. Got: {qty}"
        )
    return qty


def validate_price(price: str | None, order_type: str) -> float | None:
    """
    Validates the price field based on order type.

    Rules:
      - LIMIT orders: price is required and must be a positive number
      - MARKET orders: price is ignored (Binance fills at market price)

    Args:
        price:      Price as string from CLI, or None if not supplied.
        order_type: 'MARKET' or 'LIMIT' (already validated).

    Returns:
        Price as float for LIMIT orders, None for MARKET orders.

    Raises:
        OrderValidationError: If LIMIT order has no price, or price is invalid.
    """
    if order_type == "MARKET":
        if price is not None:
            # Not an error, just a heads-up — price is silently ignored
            pass
        return None

    # LIMIT order — price is required
    if price is None:
        raise OrderValidationError(
            "LIMIT orders require a --price argument. Example: --price 45000.00"
        )

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise OrderValidationError(
            f"Invalid price '{price}'. Must be a positive number. Example: 45000.00"
        )

    if p <= 0:
        raise OrderValidationError(
            f"Price must be greater than zero. Got: {p}"
        )

    return p


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> dict:
    """
    Convenience function: runs all validators in sequence and returns
    a clean dictionary of validated, typed values.

    Args:
        symbol:     Trading pair symbol.
        side:       BUY or SELL.
        order_type: MARKET or LIMIT.
        quantity:   Order quantity as string.
        price:      Order price as string, or None.

    Returns:
        Dict with keys: symbol, side, order_type, quantity, price.

    Raises:
        OrderValidationError: On the first validation failure encountered.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, validated_order_type)

    return {
        "symbol": validated_symbol,
        "side": validated_side,
        "order_type": validated_order_type,
        "quantity": validated_quantity,
        "price": validated_price,
    }
