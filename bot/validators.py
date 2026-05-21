from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
MIN_QTY = 0.001


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol.isalpha():
        raise ValueError(
            f"Symbol must contain only letters (e.g. BTCUSDT). Got: '{symbol}'"
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Side must be BUY or SELL. Got: '{side}'"
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {sorted(VALID_ORDER_TYPES)}. Got: '{order_type}'"
        )
    return order_type


def validate_quantity(qty: str) -> float:
    try:
        value = float(qty)
    except ValueError:
        raise ValueError(f"Quantity must be a number. Got: '{qty}'")
    if value <= 0:
        raise ValueError(f"Quantity must be positive. Got: {value}")
    if value < MIN_QTY:
        raise ValueError(f"Quantity must be at least {MIN_QTY}. Got: {value}")
    return value


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    if order_type == "MARKET":
        if price is not None:
            raise ValueError("Price should not be provided for MARKET orders.")
        return None

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders. Use --price.")
        try:
            value = float(price)
        except ValueError:
            raise ValueError(f"Price must be a number. Got: '{price}'")
        if value <= 0:
            raise ValueError(f"Price must be positive. Got: {value}")
        return value

    if price is not None:
        try:
            value = float(price)
        except ValueError:
            raise ValueError(f"Stop price must be a number. Got: '{price}'")
        if value <= 0:
            raise ValueError(f"Stop price must be positive. Got: {value}")
        return value

    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
):
    sym = validate_symbol(symbol)
    sd = validate_side(side)
    ot = validate_order_type(order_type)
    qty = validate_quantity(quantity)
    px = validate_price(price, ot)
    return {"symbol": sym, "side": sd, "order_type": ot, "quantity": qty, "price": px}