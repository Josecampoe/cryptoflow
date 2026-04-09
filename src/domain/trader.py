"""Defines the Trader domain entity for the CryptoFlow DEX engine."""

from src.models.order import Order
from src.models.order_type import OrderType
from src.structures.sorted_order_list import SortedOrderList
from src.structures.trade_log import TradeLog


class Trader:
    """Represents a market participant with a balance, portfolio, and open orders."""

    def __init__(self, trader_id: str, name: str, balance: float) -> None:
        """Initialize a Trader.

        Args:
            trader_id: Unique identifier for the trader.
            name: Human-readable display name.
            balance: Starting USDT balance.
        """
        self.trader_id: str = trader_id
        self.name: str = name
        self.balance: float = balance
        self.portfolio: dict[str, float] = {}
        self.own_orders: SortedOrderList = SortedOrderList(ascending=True)
        self._realized_pnl: float = 0.0

    def add_order(self, order: Order) -> None:
        """Track a newly placed order.

        Args:
            order: The Order to track.
        """
        self.own_orders.insert(order)

    def remove_order(self, order_id: str) -> None:
        """Stop tracking an order (filled or cancelled).

        Args:
            order_id: ID of the order to remove.
        """
        try:
            self.own_orders.remove_by_id(order_id)
        except Exception:
            pass  # Already removed or not found — safe to ignore

    def get_open_orders(self) -> list[Order]:
        """Return all currently tracked orders.

        Returns:
            List of Order objects.
        """
        return self.own_orders.traverse_forward()

    def apply_trade(self, trade: "Trade", order_type: OrderType) -> None:  # type: ignore[name-defined]
        """Update balance and portfolio after a trade execution.

        Args:
            trade: The executed Trade.
            order_type: Whether this trader was the buyer or seller.
        """
        symbol_base = trade.symbol.split("/")[0]
        cost = trade.price * trade.quantity

        if order_type == OrderType.BUY:
            self.balance -= cost
            self.portfolio[symbol_base] = (
                self.portfolio.get(symbol_base, 0.0) + trade.quantity
            )
        else:
            self.balance += cost
            self.portfolio[symbol_base] = (
                self.portfolio.get(symbol_base, 0.0) - trade.quantity
            )

    def get_pnl(self, trade_log: TradeLog) -> float:
        """Estimate unrealized PnL using the last VWAP from the trade log.

        Args:
            trade_log: The global TradeLog to read VWAP from.

        Returns:
            Estimated PnL as a float.
        """
        vwap = trade_log.get_vwap(20)
        total_position = sum(self.portfolio.values())
        return total_position * vwap

    def to_dict(self) -> dict:
        """Serialize the trader to a plain dictionary.

        Returns:
            Dictionary representation of the trader.
        """
        return {
            "trader_id": self.trader_id,
            "name": self.name,
            "balance": self.balance,
            "portfolio": dict(self.portfolio),
            "open_orders_count": self.own_orders.length(),
        }
