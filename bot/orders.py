import logging
from typing import Any, Dict

from .client import BinanceClient, BinanceAPIError

logger = logging.getLogger("trading_bot.orders")


def _build_result(response: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "orderId":     response.get("orderId"),
        "symbol":      response.get("symbol"),
        "side":        response.get("side"),
        "type":        response.get("type"),
        "status":      response.get("status"),
        "origQty":     response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "avgPrice":    response.get("avgPrice"),
        "price":       response.get("price"),
        "timeInForce": response.get("timeInForce"),
        "updateTime":  response.get("updateTime"),
    }


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    params = {
        "symbol":   symbol,
        "side":     side,
        "type":     "MARKET",
        "quantity": quantity,
    }

    logger.info(
        "Placing MARKET order | symbol=%s side=%s qty=%s",
        symbol, side, quantity,
    )

    response = client.place_order(**params)
    result = _build_result(response)

    logger.info(
        "MARKET order placed successfully | orderId=%s status=%s",
        result["orderId"],
        result["status"],
    )

    return result


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    params = {
        "symbol":      symbol,
        "side":        side,
        "type":        "LIMIT",
        "quantity":    quantity,
        "price":       price,
        "timeInForce": time_in_force,
    }

    logger.info(
        "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s",
        symbol, side, quantity, price,
    )

    response = client.place_order(**params)
    result = _build_result(response)

    logger.info(
        "LIMIT order placed successfully | orderId=%s status=%s",
        result["orderId"],
        result["status"],
    )

    return result


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> Dict[str, Any]:
    params = {
        "symbol":    symbol,
        "side":      side,
        "type":      "STOP_MARKET",
        "quantity":  quantity,
        "stopPrice": stop_price,
    }

    logger.info(
        "Placing STOP_MARKET order | symbol=%s side=%s qty=%s stopPrice=%s",
        symbol, side, quantity, stop_price,
    )

    response = client.place_order(**params)
    result = _build_result(response)

    logger.info(
        "STOP_MARKET order placed | orderId=%s status=%s",
        result["orderId"],
        result["status"],
    )

    return result