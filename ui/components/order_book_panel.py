"""OrderBookPanel — professional bid/ask book with depth bars and spread."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.theme import Theme
from ui.components.labels import Labels


class OrderBookPanel:
    """Renders the order book with depth visualization and spread indicator."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize the panel.

        Args:
            engine: The MatchingEngine used to fetch market data.
        """
        self._engine: MatchingEngine = engine
        self._symbol: str = "BTC/USDT"
        self._asks_col: ft.Column = ft.Column(spacing=1, expand=True)
        self._bids_col: ft.Column = ft.Column(spacing=1, expand=True)
        self._spread_text: ft.Text = ft.Text("", color=Theme.YELLOW,
                                              size=Theme.FONT_SIZE_XS,
                                              font_family=Theme.FONT_MONO)
        self._last_price: ft.Text = ft.Text("", color=Theme.TEXT_PRIMARY,
                                             size=Theme.FONT_SIZE_XL,
                                             font_family=Theme.FONT_MONO,
                                             weight=ft.FontWeight.BOLD)

    def _header_row(self) -> ft.Control:
        """Build the column header row.

        Returns:
            A ft.Row with column labels.
        """
        def col(text: str, align: ft.TextAlign = ft.TextAlign.RIGHT) -> ft.Container:
            return ft.Container(
                content=ft.Text(text, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                                weight=ft.FontWeight.W_600, text_align=align),
                expand=True,
            )
        return ft.Container(
            content=ft.Row(controls=[col(Labels.COL_PRICE, ft.TextAlign.LEFT),
                                     col(Labels.COL_QTY),
                                     col(Labels.COL_TOTAL)], spacing=4),
            padding=ft.padding.symmetric(horizontal=8, vertical=4),
            border=ft.border.only(bottom=ft.BorderSide(1, Theme.BORDER)),
        )

    def _make_row(self, price: float, qty: float, total: float,
                  max_total: float, is_bid: bool) -> ft.Control:
        """Build a single order book row with a depth bar background.

        Args:
            price: Order price.
            qty: Order quantity.
            total: Cumulative total.
            max_total: Maximum total for bar scaling.
            is_bid: True for buy side, False for sell side.

        Returns:
            A ft.Stack with depth bar and text overlay.
        """
        color = Theme.GREEN if is_bid else Theme.RED
        bar_color = Theme.GREEN_DIM if is_bid else Theme.RED_DIM
        pct = min(total / max_total, 1.0) if max_total > 0 else 0

        bar = ft.Container(
            bgcolor=bar_color,
            border_radius=2,
            width=pct * 260,
            height=22,
            alignment=ft.alignment.center_right if is_bid else ft.alignment.center_left,
        )
        text_row = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(f"{price:,.2f}", color=color,
                                        size=Theme.FONT_SIZE_SM,
                                        font_family=Theme.FONT_MONO,
                                        weight=ft.FontWeight.W_600),
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Text(f"{qty:.4f}", color=Theme.TEXT_SECONDARY,
                                        size=Theme.FONT_SIZE_SM,
                                        font_family=Theme.FONT_MONO,
                                        text_align=ft.TextAlign.RIGHT),
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Text(f"{total:,.2f}", color=Theme.TEXT_MUTED,
                                        size=Theme.FONT_SIZE_XS,
                                        font_family=Theme.FONT_MONO,
                                        text_align=ft.TextAlign.RIGHT),
                        expand=True,
                    ),
                ],
                spacing=4,
            ),
            padding=ft.padding.symmetric(horizontal=8, vertical=2),
        )
        return ft.Stack(controls=[bar, text_row], height=22)

    def refresh(self, symbol: str) -> None:
        """Rebuild the book rows from engine data.

        Args:
            symbol: Trading pair to display.
        """
        self._symbol = symbol
        data = self._engine.get_market_data(symbol)
        bids = data["bids"]
        asks = data["asks"]

        # Cumulative totals
        bid_totals: list[float] = []
        running = 0.0
        for o in bids:
            running += o["price"] * o["remaining_quantity"]
            bid_totals.append(running)

        ask_totals: list[float] = []
        running = 0.0
        for o in asks:
            running += o["price"] * o["remaining_quantity"]
            ask_totals.append(running)

        max_bid = bid_totals[-1] if bid_totals else 1
        max_ask = ask_totals[-1] if ask_totals else 1
        max_total = max(max_bid, max_ask, 1)

        self._asks_col.controls = [
            self._make_row(o["price"], o["remaining_quantity"], ask_totals[i], max_total, False)
            for i, o in enumerate(reversed(asks))
        ]
        self._bids_col.controls = [
            self._make_row(o["price"], o["remaining_quantity"], bid_totals[i], max_total, True)
            for i, o in enumerate(bids)
        ]

        # Spread
        if bids and asks:
            spread = asks[0]["price"] - bids[0]["price"]
            spread_pct = (spread / asks[0]["price"]) * 100
            self._spread_text.value = f"{Labels.SPREAD_LABEL}: {spread:,.2f}  ({spread_pct:.3f}%)"
            self._last_price.value = f"{asks[0]['price']:,.2f}"
        else:
            self._spread_text.value = ""
            self._last_price.value = "—"

    def build(self) -> ft.Control:
        """Return the panel's root control.

        Returns:
            A ft.Container with the full order book layout.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(Labels.ORDER_BOOK_TITLE, style=Theme.title_style()),
                        ],
                    ),
                    ft.Container(height=1, bgcolor=Theme.BORDER),
                    self._header_row(),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Container(
                                    content=ft.Text(Labels.ASKS_LABEL, color=Theme.RED,
                                                    size=Theme.FONT_SIZE_XS,
                                                    weight=ft.FontWeight.W_600),
                                    padding=ft.padding.only(left=8, top=6, bottom=2),
                                ),
                                self._asks_col,
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            self._last_price,
                                            self._spread_text,
                                        ],
                                        spacing=16,
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    ),
                                    padding=ft.padding.symmetric(horizontal=8, vertical=6),
                                    bgcolor=Theme.BG_ELEVATED,
                                    border_radius=4,
                                ),
                                ft.Container(
                                    content=ft.Text(Labels.BIDS_LABEL, color=Theme.GREEN,
                                                    size=Theme.FONT_SIZE_XS,
                                                    weight=ft.FontWeight.W_600),
                                    padding=ft.padding.only(left=8, top=6, bottom=2),
                                ),
                                self._bids_col,
                            ],
                            spacing=0,
                        ),
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            padding=0,
            expand=True,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
