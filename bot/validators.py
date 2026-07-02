"""Input validation helpers for order placement."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when CLI input fails validation."""


def normalize_symbol(symbol: str) -> str:
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol is required, for example BTCUSDT.")
    return symbol.strip().upper()


def normalize_side(side: str) -> str:
    normalized = side.strip().upper() if side else ""
    if normalized not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return normalized


def normalize_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper() if order_type else ""
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return normalized


def validate_positive_decimal(value: str, field_name: str) -> str:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid number.") from None

    if number <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")

    return format(number, "f")


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str]:
    """Validate and normalize order input from the CLI."""
    normalized_type = normalize_order_type(order_type)
    normalized_price = None

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        normalized_price = validate_positive_decimal(price, "Price")

    if normalized_type == "MARKET" and price is not None:
        raise ValidationError("Price should not be supplied for MARKET orders.")

    order = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": validate_positive_decimal(quantity, "Quantity"),
    }

    if normalized_price is not None:
        order["price"] = normalized_price

    return order

