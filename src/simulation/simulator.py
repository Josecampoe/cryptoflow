"""Pre-loads traders and orders into the engine for the workshop demo."""

from __future__ import annotations
import uuid
from datetime import datetime, timedelta
from src.engine.matching_engine import MatchingEngine
from src.domain.trader import Trader
from src.models.order import Order
from src.models.order_type import OrderType


class Simulator:
    """Seeds the MatchingEngine with traders, limit orders, and market orders."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize the Simulator with a MatchingEngine reference.

        Args:
            engine: The MatchingEngine to populate.
        """
        self._engine: MatchingEngine = engine

    def _make_order(
        self,
        trader_id: str,
        symbol: str,
        order_type: OrderType,
        price: float,
        quantity: float,
        seconds_ago: int = 0,
    ) -> Order:
        """Build an Order with a controlled timestamp.

        Args:
            trader_id: Owning trader.
            symbol: Trading pair.
            order_type: BUY or SELL.
            price: Limit price.
            quantity: Order quantity.
            seconds_ago: How many seconds in the past to set the timestamp.

        Returns:
            A new Order instance.
        """
        return Order(
            order_id=f"ORD-{uuid.uuid4().hex[:8]}",
            trader_id=trader_id,
            symbol=symbol,
            order_type=order_type,
            price=price,
            quantity=quantity,
            timestamp=datetime.utcnow() - timedelta(seconds=seconds_ago),
        )

    def run(self) -> None:
        """Seed the engine with traders, limit orders, and market orders."""
        # --- Traders ---
        alice = Trader("alice", "Alice", 50_000.0)
        bob = Trader("bob", "Bob", 30_000.0)
        carol = Trader("carol", "Carol", 75_000.0)
        dave = Trader("dave", "Dave", 20_000.0)

        for trader in (alice, bob, carol, dave):
            self._engine.register_trader(trader)

        # --- BTC/USDT limit orders (6 orders) ---
        btc_orders = [
            # Asks (sell side) — ascending prices
            self._make_order("alice", "BTC/USDT", OrderType.SELL, 67_500.0, 0.5, 60),
            self._make_order("bob",   "BTC/USDT", OrderType.SELL, 67_800.0, 0.3, 50),
            self._make_order("carol", "BTC/USDT", OrderType.SELL, 68_200.0, 0.8, 40),
            # Bids (buy side) — descending prices
            self._make_order("dave",  "BTC/USDT", OrderType.BUY,  67_000.0, 0.4, 30),
            self._make_order("alice", "BTC/USDT", OrderType.BUY,  66_500.0, 0.6, 20),
            self._make_order("bob",   "BTC/USDT", OrderType.BUY,  66_000.0, 1.0, 10),
        ]

        # --- ETH/USDT limit orders (6 orders) ---
        eth_orders = [
            # Asks
            self._make_order("carol", "ETH/USDT", OrderType.SELL, 3_500.0, 2.0, 55),
            self._make_order("dave",  "ETH/USDT", OrderType.SELL, 3_520.0, 1.5, 45),
            self._make_order("alice", "ETH/USDT", OrderType.SELL, 3_550.0, 3.0, 35),
            # Bids
            self._make_order("bob",   "ETH/USDT", OrderType.BUY,  3_480.0, 2.5, 25),
            self._make_order("carol", "ETH/USDT", OrderType.BUY,  3_460.0, 1.0, 15),
            self._make_order("dave",  "ETH/USDT", OrderType.BUY,  3_440.0, 4.0,  5),
        ]

        for order in btc_orders + eth_orders:
            self._engine.submit_order(order)

        # --- Market orders ---
        # Full fill: buy 0.3 BTC at market (matches bob's ask at 67,800)
        self._engine.submit_market_order("carol", OrderType.BUY, "BTC/USDT", 0.3)

        # Partial fill: buy 3.0 ETH at market (carol has 2.0 → partial, then dave's 1.5 covers rest)
        self._engine.submit_market_order("bob", OrderType.BUY, "ETH/USDT", 3.0)
