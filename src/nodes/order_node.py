"""Defines the OrderNode used in doubly linked list structures."""

from __future__ import annotations
from typing import Optional
from src.models.order import Order


class OrderNode:
    """A node in a doubly linked list that wraps an Order."""

    def __init__(self, order: Order) -> None:
        """Initialize an OrderNode.

        Args:
            order: The Order instance stored in this node.
        """
        self.order: Order = order
        self.next: Optional[OrderNode] = None
        self.prev: Optional[OrderNode] = None
