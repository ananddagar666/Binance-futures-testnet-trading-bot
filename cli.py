"""Command-line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Any

from bot.client import BinanceAPIError, BinanceClientError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import build_order_payload
from bot.validators import ValidationError


logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance USD-M Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, for example 0.001")
    parser.add_argument("--price", help="Limit price. Required for LIMIT orders.")
    return parser.parse_args()


def print_request_summary(payload: dict[str, Any]) -> None:
    print("\nOrder Request Summary")
    print("---------------------")
    print(f"Symbol: {payload['symbol']}")
    print(f"Side: {payload['side']}")
    print(f"Type: {payload['type']}")
    print(f"Quantity: {payload['quantity']}")
    if payload["type"] == "LIMIT":
        print(f"Price: {payload['price']}")
        print(f"Time In Force: {payload['timeInForce']}")


def print_order_response(response: dict[str, Any]) -> None:
    print("\nOrder Response")
    print("--------------")
    print(f"Order ID: {response.get('orderId', 'N/A')}")
    print(f"Status: {response.get('status', 'N/A')}")
    print(f"Executed Qty: {response.get('executedQty', response.get('cumQty', 'N/A'))}")
    print(f"Avg Price: {response.get('avgPrice', 'N/A')}")
    print(f"Client Order ID: {response.get('clientOrderId', 'N/A')}")
    print("\nSUCCESS: Order placed successfully.")


def main() -> int:
    setup_logging()
    args = parse_args()

    try:
        payload = build_order_payload(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        print_request_summary(payload)

        client = BinanceFuturesClient()
        response = client.place_order(payload)
        print_order_response(response)
        return 0

    except ValidationError as exc:
        logger.warning("Validation error: %s", exc)
        print(f"\nFAILURE: Invalid input. {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"\nFAILURE: Binance API error. {exc}", file=sys.stderr)
        if exc.payload:
            print(f"Details: {exc.payload}", file=sys.stderr)
        return 1
    except BinanceClientError as exc:
        logger.error("Client error: %s", exc)
        print(f"\nFAILURE: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected application error")
        print(f"\nFAILURE: Unexpected error. {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

