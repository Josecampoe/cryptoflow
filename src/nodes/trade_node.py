"""Defines the TradeNode used in the TradeLog doubly linked list."""

from __future__ import annotations
from typing import Optional
from src.models.trade import Trade


class TradeNode:
    """A node in a doubly linked list that wraps a Trade."""

    def __init__(self, trade: Trade) -> None:
        """Initialize a TradeNode.

        Args:
            trade: The Trade instance stored in this node.
        """
        self.trade: Trade = trade
        self.next: Optional[TradeNode] = None
        self.prev: Optional[TradeNode] = None
