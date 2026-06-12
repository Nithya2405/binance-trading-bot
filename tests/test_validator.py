"""
test_validator.py
-----------------
Unit tests for the validator module.

Why this exists:
  - Validator is pure logic with no external dependencies — ideal
    to test in isolation.
  - Demonstrates you know testing exists without over-engineering it.
  - For an intern assignment, even 10 focused tests is impressive.

Run with:
  pytest tests/ -v
"""

import pytest

from bot.exceptions import OrderValidationError
from bot.validator import (
    validate_all,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


# ── validate_symbol ───────────────────────────────────────────────────────────

class TestValidateSymbol:
    def test_valid_symbol_uppercase(self):
        assert validate_symbol("BTCUSDT") == "BTCUSDT"

    def test_valid_symbol_lowercase_normalised(self):
        """Lowercase input should be normalised to uppercase."""
        assert validate_symbol("btcusdt") == "BTCUSDT"

    def test_valid_symbol_strips_whitespace(self):
        assert validate_symbol("  BTCUSDT  ") == "BTCUSDT"

    def test_empty_symbol_raises(self):
        with pytest.raises(OrderValidationError):
            validate_symbol("")

    def test_whitespace_only_raises(self):
        with pytest.raises(OrderValidationError):
            validate_symbol("   ")


# ── validate_side ─────────────────────────────────────────────────────────────

class TestValidateSide:
    def test_buy_valid(self):
        assert validate_side("BUY") == "BUY"

    def test_sell_valid(self):
        assert validate_side("SELL") == "SELL"

    def test_lowercase_normalised(self):
        assert validate_side("buy") == "BUY"

    def test_invalid_side_raises(self):
        with pytest.raises(OrderValidationError):
            validate_side("HOLD")

    def test_empty_side_raises(self):
        with pytest.raises(OrderValidationError):
            validate_side("")


# ── validate_order_type ───────────────────────────────────────────────────────

class TestValidateOrderType:
    def test_market_valid(self):
        assert validate_order_type("MARKET") == "MARKET"

    def test_limit_valid(self):
        assert validate_order_type("LIMIT") == "LIMIT"

    def test_lowercase_normalised(self):
        assert validate_order_type("limit") == "LIMIT"

    def test_invalid_type_raises(self):
        with pytest.raises(OrderValidationError):
            validate_order_type("STOP")


# ── validate_quantity ─────────────────────────────────────────────────────────

class TestValidateQuantity:
    def test_valid_quantity(self):
        assert validate_quantity("0.001") == 0.001

    def test_integer_quantity(self):
        assert validate_quantity("1") == 1.0

    def test_zero_raises(self):
        with pytest.raises(OrderValidationError):
            validate_quantity("0")

    def test_negative_raises(self):
        with pytest.raises(OrderValidationError):
            validate_quantity("-1")

    def test_non_numeric_raises(self):
        with pytest.raises(OrderValidationError):
            validate_quantity("abc")

    def test_empty_raises(self):
        with pytest.raises(OrderValidationError):
            validate_quantity("")


# ── validate_price ────────────────────────────────────────────────────────────

class TestValidatePrice:
    def test_limit_order_with_valid_price(self):
        assert validate_price("45000.00", "LIMIT") == 45000.0

    def test_market_order_price_ignored(self):
        """MARKET orders return None regardless of price input."""
        assert validate_price("99999", "MARKET") is None

    def test_market_order_no_price(self):
        assert validate_price(None, "MARKET") is None

    def test_limit_order_no_price_raises(self):
        with pytest.raises(OrderValidationError):
            validate_price(None, "LIMIT")

    def test_limit_order_zero_price_raises(self):
        with pytest.raises(OrderValidationError):
            validate_price("0", "LIMIT")

    def test_limit_order_negative_price_raises(self):
        with pytest.raises(OrderValidationError):
            validate_price("-100", "LIMIT")

    def test_limit_order_non_numeric_raises(self):
        with pytest.raises(OrderValidationError):
            validate_price("abc", "LIMIT")


# ── validate_all ──────────────────────────────────────────────────────────────

class TestValidateAll:
    def test_valid_market_order(self):
        result = validate_all(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0.001",
            price=None,
        )
        assert result["symbol"] == "BTCUSDT"
        assert result["side"] == "BUY"
        assert result["order_type"] == "MARKET"
        assert result["quantity"] == 0.001
        assert result["price"] is None

    def test_valid_limit_order(self):
        result = validate_all(
            symbol="ethusdt",
            side="sell",
            order_type="limit",
            quantity="0.5",
            price="3000.00",
        )
        assert result["symbol"] == "ETHUSDT"
        assert result["side"] == "SELL"
        assert result["order_type"] == "LIMIT"
        assert result["quantity"] == 0.5
        assert result["price"] == 3000.0

    def test_invalid_symbol_raises(self):
        with pytest.raises(OrderValidationError):
            validate_all("", "BUY", "MARKET", "0.001", None)

    def test_limit_without_price_raises(self):
        with pytest.raises(OrderValidationError):
            validate_all("BTCUSDT", "BUY", "LIMIT", "0.001", None)
