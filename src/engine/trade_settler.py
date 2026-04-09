"""TradeSettler — applies trade results to trader state."""

from __future__ import annotations
from src.models.order_type import OrderType
from src.models.trade import Trade
from src.domain.trader import Trader
from src.structures.trade_log import TradeLog


class TradeSettler:
    """Updates trader balances, portfolios, and open-order lists after trades."""

    def __init__(
        self,
        traders: dict[str, Trader],
        trade_log: TradeLog,
        books_snapshot_fn: callable,
    ) -> None:
        """Initialize the TradeSettler.

        Args:
            traders: Mapping of trader_id → Trader.
            trade_log: The global TradeLog to append trades to.
            books_snapshot_fn: Callable(order_id) → bool that returns True when
                               the order is no longer in any book.
        """
        self._traders: dict[str, Trader] = traders
        self._trade_log: TradeLog = trade_log
        self._is_done: callable = books_snapshot_fn

    def find_trader_by_order(self, order_id: str) -> Trader | None:
        """Find the trader who owns *order_id* in their own_orders list.

        Args:
            order_id: The order ID to look up.

        Returns:
            The owning Trader, or None.
        """
        for trader in self._traders.values():
            if trader.own_orders.find_by_id(order_id) is not None:
                return trader
        return None

    def settle(self, trades: list[Trade]) -> None:
        """Record trades and update both sides' trader state.

        Args:
            trades: Trades to settle.
        """
        for trade in trades:
            self._trade_log.append(trade)
            buy_trader = self.find_trader_by_order(trade.buy_order_id)
            sell_trader = self.find_trader_by_order(trade.sell_order_id)
            if buy_trader:
                buy_trader.apply_trade(trade, OrderType.BUY)
                if self._is_done(trade.buy_order_id):
                    buy_trader.remove_order(trade.buy_order_id)
            if sell_trader:
                sell_trader.apply_trade(trade, OrderType.SELL)
                if self._is_done(trade.sell_order_id):
                    sell_trader.remove_order(trade.sell_order_id)

    def settle_market(
        self, trades: list[Trade], initiator: Trader, order_type: OrderType
    ) -> None:
        """Settle trades where the initiating trader is not in own_orders.

        Args:
            trades: Trades to settle.
            initiator: The trader who placed the market order.
            order_type: BUY or SELL — determines which side the initiator is on.
        """
        for trade in trades:
            self._trade_log.append(trade)
            buy_trader = self.find_trader_by_order(trade.buy_order_id)
            sell_trader = self.find_trader_by_order(trade.sell_order_id)

            if order_type == OrderType.BUY and buy_trader is None:
                buy_trader = initiator
            elif order_type == OrderType.SELL and sell_trader is None:
                sell_trader = initiator

            if buy_trader:
                buy_trader.apply_trade(trade, OrderType.BUY)
                buy_trader.remove_order(trade.buy_order_id)
            if sell_trader:
                sell_trader.apply_trade(trade, OrderType.SELL)
                if self._is_done(trade.sell_order_id):
                    sell_trader.remove_order(trade.sell_order_id)
