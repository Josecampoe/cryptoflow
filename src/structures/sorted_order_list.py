"""Doubly linked list sorted by price for the CryptoFlow DEX order book."""

from __future__ import annotations
from typing import Optional
from src.models.order import Order
from src.nodes.order_node import OrderNode
from src.exceptions.exchange_errors import OrderNotFoundError


class SortedOrderList:
    """Doubly linked list keeping orders sorted by price (FIFO tie-break).

    ascending=True  → head = lowest price (ask side).
    ascending=False → head = highest price (bid side).
    """

    def __init__(self, ascending: bool = True) -> None:
        """Initialize an empty SortedOrderList.

        Args:
            ascending: True for asks, False for bids.
        """
        self._head: Optional[OrderNode] = None
        self._tail: Optional[OrderNode] = None
        self._size: int = 0
        self._ascending: bool = ascending

    def _comes_before(self, a: Order, b: Order) -> bool:
        """Return True if *a* should precede *b* in the list."""
        if a.price != b.price:
            return a.price < b.price if self._ascending else a.price > b.price
        return a.timestamp < b.timestamp

    def insert(self, order: Order) -> None:
        """Insert *order* maintaining sorted order.

        Args:
            order: The Order to insert.
        """
        new_node = OrderNode(order)
        if self._head is None:
            self._head = self._tail = new_node
            self._size += 1
            return

        current = self._head
        while current is not None and not self._comes_before(order, current.order):
            current = current.next

        if current is None:
            new_node.prev = self._tail
            self._tail.next = new_node  # type: ignore[union-attr]
            self._tail = new_node
        elif current.prev is None:
            new_node.next = self._head
            self._head.prev = new_node
            self._head = new_node
        else:
            prev_node = current.prev
            new_node.next = current
            new_node.prev = prev_node
            prev_node.next = new_node
            current.prev = new_node

        self._size += 1

    def _unlink(self, node: OrderNode) -> None:
        """Detach *node* from the list without returning it."""
        if node.prev:
            node.prev.next = node.next
        else:
            self._head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self._tail = node.prev
        node.next = node.prev = None
        self._size -= 1

    def remove_by_id(self, order_id: str) -> Order:
        """Remove and return the order with *order_id*.

        Raises:
            OrderNotFoundError: If the ID is not present.
        """
        node = self.find_by_id(order_id)
        if node is None:
            raise OrderNotFoundError(order_id)
        self._unlink(node)
        return node.order

    def find_by_id(self, order_id: str) -> Optional[OrderNode]:
        """Return the node for *order_id*, or None if absent."""
        current = self._head
        while current is not None:
            if current.order.order_id == order_id:
                return current
            current = current.next
        return None

    def peek_head(self) -> Optional[Order]:
        """Return the best-priced order without removing it."""
        return self._head.order if self._head else None

    def traverse_forward(self) -> list[Order]:
        """Return all orders head → tail."""
        result: list[Order] = []
        current = self._head
        while current is not None:
            result.append(current.order)
            current = current.next
        return result

    def traverse_backward(self) -> list[Order]:
        """Return all orders tail → head."""
        result: list[Order] = []
        current = self._tail
        while current is not None:
            result.append(current.order)
            current = current.prev
        return result

    def length(self) -> int:
        """Return the number of orders in the list."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the list is empty."""
        return self._size == 0
