#!/usr/bin/env python3

import argparse
import json
import sys

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceAPIError
from bot.validators import validate_all
from bot import orders

import requests


def print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def print_order_summary(symbol, side, order_type, quantity, price) -> None:
    print_separator()
    print("  ORDER REQUEST SUMMARY")
    print_separator()
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")

    if price is not None:
        print(f"  Price      : {price}")

    print_separator()


def print_order_result(result: dict) -> None:
    print("\n  ORDER RESPONSE")
    print_separator()
    print(f"  Order ID     : {result.get('orderId')}")
    print(f"  Status       : {result.get('status')}")
    print(f"  Symbol       : {result.get('symbol')}")
    print(f"  Side         : {result.get('side')}")
    print(f"  Type         : {result.get('type')}")
    print(f"  Orig Qty     : {result.get('origQty')}")
    print(f"  Executed Qty : {result.get('executedQty')}")

    avg = result.get("avgPrice")
    if avg and float(avg) > 0:
        print(f"  Avg Price    : {avg}")

    px = result.get("price")
    if px and float(px) > 0:
        print(f"  Limit Price  : {px}")

    tif = result.get("timeInForce")
    if tif:
        print(f"  Time in Force: {tif}")

    print_separator()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.01
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.01 --price 50000
  python cli.py --symbol ETHUSDT --side BUY  --type STOP_MARKET --quantity 0.1 --price 2500
        """,
    )

    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        help="MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        help="Order quantity (e.g. 0.01)",
    )
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="Limit/stop price (required for LIMIT)",
    )

    return parser


def main() -> None:
    logger = setup_logging()
    parser = build_parser()
    args = parser.parse_args()

    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValueError as exc:
        print(f"\n  [ERROR] Invalid input: {exc}\n")
        logger.error("Input validation failed: %s", exc)
        sys.exit(1)

    print_order_summary(
        params["symbol"],
        params["side"],
        params["order_type"],
        params["quantity"],
        params["price"],
    )

    try:
        client = BinanceClient()
    except ValueError as exc:
        print(f"\n  [ERROR] Configuration error: {exc}\n")
        logger.error("Client init failed: %s", exc)
        sys.exit(1)

    try:
        if params["order_type"] == "MARKET":
            result = orders.place_market_order(
                client,
                params["symbol"],
                params["side"],
                params["quantity"],
            )

        elif params["order_type"] == "LIMIT":
            result = orders.place_limit_order(
                client,
                params["symbol"],
                params["side"],
                params["quantity"],
                params["price"],
            )

        elif params["order_type"] == "STOP_MARKET":
            result = orders.place_stop_market_order(
                client,
                params["symbol"],
                params["side"],
                params["quantity"],
                params["price"],
            )

        print_order_result(result)

        print("\n  ✓ Order placed successfully!\n")

        logger.info(
            "Order completed successfully: %s",
            json.dumps(result),
        )

    except BinanceAPIError as exc:
        print(f"\n  [API ERROR] Code {exc.code}: {exc.message}\n")
        logger.error("API error: code=%s msg=%s", exc.code, exc.message)
        sys.exit(1)

    except requests.exceptions.ConnectionError:
        print(
            "\n  [NETWORK ERROR] Could not reach Binance testnet. "
            "Check your connection.\n"
        )
        logger.error("Network connection error")
        sys.exit(1)

    except requests.exceptions.Timeout:
        print("\n  [TIMEOUT] Request timed out. Binance testnet may be slow.\n")
        logger.error("Request timed out")
        sys.exit(1)

    except Exception as exc:
        print(f"\n  [UNEXPECTED ERROR] {exc}\n")
        logger.exception("Unexpected error: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()