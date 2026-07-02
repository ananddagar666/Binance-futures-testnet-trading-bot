"""Order placement service."""

from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_input


def build_order_payload(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, Any]:
    """Validate input and build a Binance-compatible order payload."""
    order = validate_order_input(symbol, side, order_type, quantity, price)

    payload: dict[str, Any] = {
        "symbol": order["symbol"],
        "side": order["side"],
        "type": order["type"],
        "quantity": order["quantity"],
    }

    if order["type"] == "LIMIT":
        payload["price"] = order["price"]
        payload["timeInForce"] = "GTC"

    return payload


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, Any]:
    """Place a futures order using a configured Binance client."""
    payload = build_order_payload(symbol, side, order_type, quantity, price)
    return client.place_order(payload)

