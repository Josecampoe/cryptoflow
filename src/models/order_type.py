"""Defines the OrderType enumeration for the CryptoFlow DEX engine."""

from enum import Enum


class OrderType(Enum):
    """Represents the side of an order in the exchange."""

    BUY = "BUY"
    SELL = "SELL"
