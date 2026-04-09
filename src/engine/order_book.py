"""Manages the bid and ask sides of a single trading pair order book."""

from __future__ import annotations
import uuid
from datetime import datetime
from src.models.order import Order
from src.models.order_type import OrderType
from src.models.order_status import OrderStatus
from src.models.trade import Trade
from src.structures.sorted_order_list import SortedOrderList
from src.engine.order_matcher import OrderMatcher
from src.exceptions.exchange_errors import (
    InsufficientLiquidityError,
    InvalidOrderError,
    OrderNotFoundError,
)


class OrderBook:
    """Maintains bids (descending) and asks (ascending) for one symbol."""

    def __init__(self, symbol: str) -> None:
        """Initialize an OrderBook for *symbol*."""
        self.symbol: str = symbol
        self._bids: SortedOrderList = SortedOrderList(ascending=False)
        self._asks: SortedOrderList = SortedOrderList(ascending=True)

    def place_limit_order(self, order: Order) -> list[Trade]:
        """Add a limit order and attempt matching.

        Raises:
            InvalidOrderError: If price or quantity are non-positive.
        """
        if order.price <= 0:
            raise InvalidOrderError("Limit order price must be positive.")
        if order.quantity <= 0:
            raise InvalidOrderError("Order quantity must be positive.")
        if order.order_type == OrderType.BUY:
            self._bids.insert(order)
        else:
            self._asks.insert(order)
        return OrderMatcher.match(self._bids, self._asks, self.symbol)

    def place_market_order(
        self, trader_id: str, order_type: OrderType, symbol: str, quantity: float
    ) -> list[Trade]:
        """Sweep the opposite side greedily.

        Raises:
            InsufficientLiquidityError: If the book cannot fill the full quantity.
        """
        if quantity <= 0:
            raise InvalidOrderError("Market order quantity must be positive.")
        opposite = self._asks if order_type == OrderType.BUY else self._bids
        available = sum(o.remaining_quantity() for o in opposite.traverse_forward())
        if available < quantity:
            raise InsufficientLiquidityError(symbol, quantity, available)

        synthetic = Order(
            order_id=f"MKT-{uuid.uuid4().hex[:8]}",
            trader_id=trader_id, symbol=symbol, order_type=order_type,
            price=float("inf") if order_type == OrderType.BUY else 0.0,
            quantity=quantity, timestamp=datetime.utcnow(),
        )
        side = self._bids if order_type == OrderType.BUY else self._asks
        side.insert(synthetic)
        trades = OrderMatcher.match(self._bids, self._asks, self.symbol)
        if side.find_by_id(synthetic.order_id) is not None:
            side.remove_by_id(synthetic.order_id)
        return trades

    def cancel_order(self, order_id: str) -> Order:
        """Cancel and remove an order.

        Raises:
            OrderNotFoundError: If the order is not found.
        """
        for side in (self._bids, self._asks):
            if side.find_by_id(order_id) is not None:
                order = side.remove_by_id(order_id)
                order.status = OrderStatus.CANCELLED
                return order
        raise OrderNotFoundError(order_id)

    def modify_order(self, order_id: str, new_price: float, new_qty: float) -> list[Trade]:
        """Cancel and re-insert an order with updated price/quantity."""
        order = self.cancel_order(order_id)
        order.price = new_price
        order.quantity = new_qty
        order.filled_quantity = 0.0
        order.status = OrderStatus.OPEN
        order.timestamp = datetime.utcnow()
        return self.place_limit_order(order)

    def get_snapshot(self, depth: int = 10) -> dict:
        """Return top *depth* bids and asks as serialized dicts."""
        return {
            "symbol": self.symbol,
            "bids": [o.to_dict() for o in self._bids.traverse_forward()[:depth]],
            "asks": [o.to_dict() for o in self._asks.traverse_forward()[:depth]],
        }
