"""OrderMatcher — pure matching logic extracted from OrderBook."""

from __future__ import annotations
import uuid
from src.models.order import Order
from src.models.order_status import OrderStatus
from src.models.trade import Trade
from src.structures.sorted_order_list import SortedOrderList


class OrderMatcher:
    """Executes price-time priority matching between bids and asks."""

    @staticmethod
    def match(bids: SortedOrderList, asks: SortedOrderList, symbol: str) -> list[Trade]:
        """Match the best bid against the best ask repeatedly.

        Args:
            bids: Descending-sorted buy-side list.
            asks: Ascending-sorted sell-side list.
            symbol: Trading pair symbol for trade records.

        Returns:
            List of Trade objects produced during this matching pass.
        """
        trades: list[Trade] = []

        while not bids.is_empty() and not asks.is_empty():
            best_bid = bids.peek_head()
            best_ask = asks.peek_head()

            if best_bid is None or best_ask is None:
                break
            if best_bid.price < best_ask.price:
                break

            trade_qty = min(best_bid.remaining_quantity(), best_ask.remaining_quantity())
            trade_price = best_ask.price

            trade = Trade(
                trade_id=f"TRD-{uuid.uuid4().hex[:8]}",
                symbol=symbol,
                buy_order_id=best_bid.order_id,
                sell_order_id=best_ask.order_id,
                price=trade_price,
                quantity=trade_qty,
            )
            trades.append(trade)

            best_bid.filled_quantity += trade_qty
            best_ask.filled_quantity += trade_qty

            if best_bid.remaining_quantity() <= 0:
                best_bid.status = OrderStatus.FILLED
                bids.remove_by_id(best_bid.order_id)
            else:
                best_bid.status = OrderStatus.PARTIAL

            if best_ask.remaining_quantity() <= 0:
                best_ask.status = OrderStatus.FILLED
                asks.remove_by_id(best_ask.order_id)
            else:
                best_ask.status = OrderStatus.PARTIAL

        return trades
