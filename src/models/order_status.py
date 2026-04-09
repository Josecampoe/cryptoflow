"""Defines the OrderStatus enumeration for the CryptoFlow DEX engine."""

from enum import Enum


class OrderStatus(Enum):
    """Represents the lifecycle status of an order."""

    OPEN = "OPEN"
    PARTIAL = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
