"""Orchestrates all order books, the trade log, and registered traders."""

from __future__ import annotations
from src.models.order import Order
from src.models.order_type import OrderType
from src.models.trade import Trade
from src.engine.order_book import OrderBook
from src.engine.trade_settler import TradeSettler
from src.structures.trade_log import TradeLog
from src.domain.trader import Trader
from src.exceptions.exchange_errors import InvalidOrderError


class MatchingEngine:
    """Central engine that routes orders to the correct OrderBook and updates traders."""

    def __init__(self) -> None:
        """Initialize the MatchingEngine with empty books and an empty trade log."""
        self._books: dict[str, OrderBook] = {}
        self._traders: dict[str, Trader] = {}
        self.trade_log: TradeLog = TradeLog()
        self._settler: TradeSettler = TradeSettler(
            self._traders, self.trade_log, self._is_order_done
        )

    def _get_or_create_book(self, symbol: str) -> OrderBook:
        """Return the OrderBook for *symbol*, creating it if necessary."""
        if symbol not in self._books:
            self._books[symbol] = OrderBook(symbol)
        return self._books[symbol]

    def register_trader(self, trader: Trader) -> None:
        """Register a trader with the engine.

        Args:
            trader: The Trader to register.
        """
        self._traders[trader.trader_id] = trader

    def _is_order_done(self, order_id: str) -> bool:
        """Return True if *order_id* is absent from all books."""
        for book in self._books.values():
            snap = book.get_snapshot(depth=1000)
            for side in ("bids", "asks"):
                for od in snap[side]:
                    if od["order_id"] == order_id:
                        return False
        return True

    def submit_order(self, order: Order) -> list[Trade]:
        """Submit a limit order to the appropriate book.

        Args:
            order: The Order to submit.

        Returns:
            List of Trade objects generated.

        Raises:
            InvalidOrderError: If the trader is not registered.
        """
        if order.trader_id not in self._traders:
            raise InvalidOrderError(f"Trader '{order.trader_id}' is not registered.")
        self._traders[order.trader_id].add_order(order)
        book = self._get_or_create_book(order.symbol)
        trades = book.place_limit_order(order)
        self._settler.settle(trades)
        return trades

    def submit_market_order(
        self, trader_id: str, order_type: OrderType, symbol: str, quantity: float
    ) -> list[Trade]:
        """Submit a market order that sweeps the opposite side.

        Args:
            trader_id: ID of the trader placing the order.
            order_type: BUY or SELL.
            symbol: Trading pair symbol.
            quantity: Quantity to fill.

        Returns:
            List of Trade objects generated.
        """
        if trader_id not in self._traders:
            raise InvalidOrderError(f"Trader '{trader_id}' is not registered.")
        book = self._get_or_create_book(symbol)
        trades = book.place_market_order(trader_id, order_type, symbol, quantity)
        self._settler.settle_market(trades, self._traders[trader_id], order_type)
        return trades

    def cancel_order(self, order_id: str, symbol: str) -> Order:
        """Cancel an order in the given symbol's book.

        Args:
            order_id: ID of the order to cancel.
            symbol: Symbol of the book containing the order.

        Returns:
            The cancelled Order.
        """
        order = self._get_or_create_book(symbol).cancel_order(order_id)
        trader = self._traders.get(order.trader_id)
        if trader:
            trader.remove_order(order_id)
        return order

    def modify_order(
        self, order_id: str, symbol: str, new_price: float, new_qty: float
    ) -> list[Trade]:
        """Modify an existing order's price and quantity.

        Args:
            order_id: ID of the order to modify.
            symbol: Symbol of the book containing the order.
            new_price: New limit price.
            new_qty: New total quantity.

        Returns:
            List of Trade objects if the modified order matches.
        """
        trades = self._get_or_create_book(symbol).modify_order(order_id, new_price, new_qty)
        self._settler.settle(trades)
        return trades

    def get_market_data(self, symbol: str) -> dict:
        """Return order book snapshot and recent trades for *symbol*."""
        snapshot = self._get_or_create_book(symbol).get_snapshot(depth=10)
        all_recent = self.trade_log.get_last_n(50)
        symbol_trades = [t.to_dict() for t in all_recent if t.symbol == symbol][:20]
        return {
            "symbol": symbol,
            "bids": snapshot["bids"],
            "asks": snapshot["asks"],
            "trades": symbol_trades,
            "vwap": self.trade_log.get_vwap(20),
            "total_volume": self.trade_log.total_volume(),
        }

    def get_all_traders(self) -> list[Trader]:
        """Return all registered traders as a list."""
        return list(self._traders.values())

    def session_report(self) -> dict:
        """Return a summary report of the current trading session."""
        return {
            "total_trades": self.trade_log.size(),
            "total_volume": self.trade_log.total_volume(),
            "vwap": self.trade_log.get_vwap(1000),
            "symbols_traded": list(self._books.keys()),
            "traders": [t.to_dict() for t in self._traders.values()],
            "recent_trades": [t.to_dict() for t in self.trade_log.get_last_n(10)],
        }
