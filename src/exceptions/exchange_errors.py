"""Custom exception classes for the CryptoFlow DEX engine."""


class OrderNotFoundError(Exception):
    """Raised when an order with the given ID cannot be located."""

    def __init__(self, order_id: str) -> None:
        """Initialize OrderNotFoundError.

        Args:
            order_id: The ID that was not found.
        """
        super().__init__(f"Order '{order_id}' was not found in the book.")
        self.order_id: str = order_id


class EmptyBookError(Exception):
    """Raised when an operation requires a non-empty order book side."""

    def __init__(self, symbol: str, side: str) -> None:
        """Initialize EmptyBookError.

        Args:
            symbol: The trading pair symbol.
            side: 'buy' or 'sell'.
        """
        super().__init__(f"Order book for '{symbol}' has no {side} orders.")
        self.symbol: str = symbol
        self.side: str = side


class InsufficientLiquidityError(Exception):
    """Raised when a market order cannot be fully filled."""

    def __init__(self, symbol: str, requested_qty: float, available_qty: float) -> None:
        """Initialize InsufficientLiquidityError.

        Args:
            symbol: The trading pair symbol.
            requested_qty: Quantity the market order requested.
            available_qty: Quantity actually available in the book.
        """
        super().__init__(
            f"Insufficient liquidity for '{symbol}': "
            f"requested {requested_qty}, available {available_qty}."
        )
        self.symbol: str = symbol
        self.requested_qty: float = requested_qty
        self.available_qty: float = available_qty


class InsufficientBalanceError(Exception):
    """Raised when a trader does not have enough balance for an order."""

    def __init__(self, trader_id: str, required: float, available: float) -> None:
        """Initialize InsufficientBalanceError.

        Args:
            trader_id: The trader whose balance is insufficient.
            required: The amount required.
            available: The amount currently available.
        """
        super().__init__(
            f"Trader '{trader_id}' has insufficient balance: "
            f"required {required:.2f}, available {available:.2f}."
        )
        self.trader_id: str = trader_id
        self.required: float = required
        self.available: float = available


class InvalidOrderError(Exception):
    """Raised when an order fails validation checks."""

    def __init__(self, reason: str) -> None:
        """Initialize InvalidOrderError.

        Args:
            reason: Human-readable explanation of why the order is invalid.
        """
        super().__init__(f"Invalid order: {reason}")
        self.reason: str = reason
