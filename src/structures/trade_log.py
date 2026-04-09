"""Append-only doubly linked list of executed trades for CryptoFlow DEX."""

from __future__ import annotations
from src.models.trade import Trade
from src.nodes.trade_node import TradeNode


class TradeLog:
    """An append-only doubly linked list that records all executed trades.

    Traversal from the tail gives the most recent trades first.
    """

    def __init__(self) -> None:
        """Initialize an empty TradeLog."""
        self._head: TradeNode | None = None
        self._tail: TradeNode | None = None
        self._size: int = 0

    def append(self, trade: Trade) -> None:
        """Append a new trade to the end of the log.

        Args:
            trade: The Trade to record.
        """
        node = TradeNode(trade)
        if self._tail is None:
            self._head = self._tail = node
        else:
            node.prev = self._tail
            self._tail.next = node
            self._tail = node
        self._size += 1

    def get_last_n(self, n: int) -> list[Trade]:
        """Return the last *n* trades, most recent first.

        Args:
            n: Maximum number of trades to return.

        Returns:
            List of up to *n* Trade objects.
        """
        result: list[Trade] = []
        current = self._tail
        while current is not None and len(result) < n:
            result.append(current.trade)
            current = current.prev
        return result

    def get_vwap(self, n: int) -> float:
        """Compute the volume-weighted average price of the last *n* trades.

        Args:
            n: Number of recent trades to include.

        Returns:
            VWAP as a float, or 0.0 if there are no trades.
        """
        trades = self.get_last_n(n)
        total_value = sum(t.price * t.quantity for t in trades)
        total_volume = sum(t.quantity for t in trades)
        return total_value / total_volume if total_volume > 0 else 0.0

    def total_volume(self) -> float:
        """Return the total traded volume across all recorded trades.

        Returns:
            Sum of all trade quantities.
        """
        total: float = 0.0
        current = self._head
        while current is not None:
            total += current.trade.quantity
            current = current.next
        return total

    def size(self) -> int:
        """Return the total number of recorded trades.

        Returns:
            Integer count of trades.
        """
        return self._size
