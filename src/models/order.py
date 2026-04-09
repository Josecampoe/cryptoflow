"""Defines the Order model for the CryptoFlow DEX engine."""

from datetime import datetime
from src.models.order_type import OrderType
from src.models.order_status import OrderStatus


class Order:
    """Represents a single limit or market order placed by a trader."""

    def __init__(
        self,
        order_id: str,
        trader_id: str,
        symbol: str,
        order_type: OrderType,
        price: float,
        quantity: float,
        timestamp: datetime | None = None,
        status: OrderStatus = OrderStatus.OPEN,
        filled_quantity: float = 0.0,
    ) -> None:
        """Initialize an Order instance.

        Args:
            order_id: Unique identifier for the order.
            trader_id: Identifier of the trader who placed the order.
            symbol: Trading pair symbol (e.g. BTC/USDT).
            order_type: BUY or SELL.
            price: Limit price; 0.0 for market orders.
            quantity: Total quantity requested.
            timestamp: Creation time; defaults to now.
            status: Initial lifecycle status.
            filled_quantity: Already-filled quantity.
        """
        self.order_id: str = order_id
        self.trader_id: str = trader_id
        self.symbol: str = symbol
        self.order_type: OrderType = order_type
        self.price: float = price
        self.quantity: float = quantity
        self.filled_quantity: float = filled_quantity
        self.timestamp: datetime = timestamp or datetime.utcnow()
        self.status: OrderStatus = status

    def remaining_quantity(self) -> float:
        """Return the unfilled quantity still outstanding.

        Returns:
            Difference between total quantity and filled quantity.
        """
        return self.quantity - self.filled_quantity

    def to_dict(self) -> dict:
        """Serialize the order to a plain dictionary.

        Returns:
            Dictionary representation of the order.
        """
        return {
            "order_id": self.order_id,
            "trader_id": self.trader_id,
            "symbol": self.symbol,
            "order_type": self.order_type.value,
            "price": self.price,
            "quantity": self.quantity,
            "filled_quantity": self.filled_quantity,
            "remaining_quantity": self.remaining_quantity(),
            "timestamp": self.timestamp.isoformat(),
            "status": self.status.value,
        }
