"""
main.py
-------
CLI entrypoint for the Binance Futures Trading Bot.

This file is intentionally thin. Its only jobs are:
  1. Parse CLI arguments
  2. Call the validator
  3. Create the Binance client
  4. Place the order
  5. Print the result

No business logic lives here. Every meaningful operation
is delegated to the appropriate module.

Usage examples:
  # Market buy
  python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit sell
  python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000.00
"""

import argparse
import json
import sys

from bot.client import create_client
from bot.exceptions import BinanceClientError, OrderValidationError
from bot.logger import get_logger, setup_logger
from bot.order_manager import place_order
from bot.validator import validate_all


def parse_args() -> argparse.Namespace:
    """
    Defines and parses CLI arguments.

    Returns:
        Parsed argparse.Namespace with all argument values.
    """
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market buy:
    python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit sell:
    python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000.00
        """,
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol. Example: BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order direction: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        help="Order quantity. Example: 0.001",
    )
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="Limit price (required for LIMIT orders). Example: 45000.00",
    )

    return parser.parse_args()


def main() -> None:
    """
    Main execution flow:
      1. Setup logging
      2. Parse CLI args
      3. Validate inputs
      4. Create Binance client
      5. Place order
      6. Display result
    """
    # ── Setup logging first so every subsequent step is logged ───────────────
    setup_logger()
    logger = get_logger()

    logger.info("=" * 60)
    logger.info("Binance Futures Trading Bot — Session Start")
    logger.info("=" * 60)

    # ── Parse CLI arguments ──────────────────────────────────────────────────
    args = parse_args()

    # ── Validate inputs ──────────────────────────────────────────────────────
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        logger.info(f"Input validation passed: {params}")

    except OrderValidationError as e:
        logger.error(f"Validation failed: {e}")
        print(f"\n[ERROR] Invalid input: {e}\n")
        sys.exit(1)

    # ── Create Binance client ────────────────────────────────────────────────
    try:
        client = create_client()

    except BinanceClientError as e:
        logger.error(f"Client creation failed: {e}")
        print(f"\n[ERROR] Connection failed: {e}\n")
        sys.exit(1)

    # ── Place order ──────────────────────────────────────────────────────────
    try:
        result = place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )

    except BinanceClientError as e:
        logger.error(f"Order failed: {e}")
        print(f"\n[ERROR] Order failed: {e}\n")
        sys.exit(1)

    # ── Display result ───────────────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("  ORDER PLACED SUCCESSFULLY")
    print("=" * 50)
    print(json.dumps(result, indent=2))
    print("=" * 50 + "\n")

    logger.info("Session complete.")


if __name__ == "__main__":
    main()
