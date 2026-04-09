"""Defines the Trade model for the CryptoFlow DEX engine."""

from datetime import datetime


class Trade:
    """Represents an executed match between a buy order and a sell order."""

    def __init__(
        self,
        trade_id: str,
        symbol: str,
        buy_order_id: str,
        sell_order_id: str,
        price: float,
        quantity: float,
        timestamp: datetime | None = None,
    ) -> None:
        """Initialize a Trade instance.

        Args:
            trade_id: Unique identifier for the trade.
            symbol: Trading pair symbol.
            buy_order_id: ID of the matched buy order.
            sell_order_id: ID of the matched sell order.
            price: Execution price (sell-side price).
            quantity: Quantity exchanged.
            timestamp: Execution time; defaults to now.
        """
        self.trade_id: str = trade_id
        self.symbol: str = symbol
        self.buy_order_id: str = buy_order_id
        self.sell_order_id: str = sell_order_id
        self.price: float = price
        self.quantity: float = quantity
        self.timestamp: datetime = timestamp or datetime.utcnow()

    def to_dict(self) -> dict:
        """Serialize the trade to a plain dictionary.

        Returns:
            Dictionary representation of the trade.
        """
        return {
            "trade_id": self.trade_id,
            "symbol": self.symbol,
            "buy_order_id": self.buy_order_id,
            "sell_order_id": self.sell_order_id,
            "price": self.price,
            "quantity": self.quantity,
            "timestamp": self.timestamp.isoformat(),
        }
