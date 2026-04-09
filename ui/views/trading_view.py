"""TradingView — main trading tab with header stats, book, form and feed."""

from __future__ import annotations
import asyncio
import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.order_book_panel import OrderBookPanel
from ui.components.place_order_form import PlaceOrderForm
from ui.components.trade_feed import TradeFeed
from ui.components.theme import Theme
from ui.components.labels import Labels


class TradingView:
    """Composes the header stats bar, order book, order form and trade feed."""

    DEFAULT_SYMBOL: str = "BTC/USDT"

    def __init__(self, engine: MatchingEngine, page: ft.Page) -> None:
        """Initialize TradingView.

        Args:
            engine: The MatchingEngine dependency.
            page: The Flet page.
        """
        self._engine: MatchingEngine = engine
        self._page: ft.Page = page
        self._book_panel: OrderBookPanel = OrderBookPanel(engine)
        self._order_form: PlaceOrderForm = PlaceOrderForm(engine, page)
        self._trade_feed: TradeFeed = TradeFeed(engine)
        self._symbol: str = self.DEFAULT_SYMBOL
        self._stat_trades: ft.Text = ft.Text("0", color=Theme.TEXT_PRIMARY,
                                              size=Theme.FONT_SIZE_XL,
                                              font_family=Theme.FONT_MONO,
                                              weight=ft.FontWeight.BOLD)
        self._stat_volume: ft.Text = ft.Text("0.00", color=Theme.TEXT_PRIMARY,
                                              size=Theme.FONT_SIZE_XL,
                                              font_family=Theme.FONT_MONO,
                                              weight=ft.FontWeight.BOLD)
        self._stat_vwap: ft.Text = ft.Text("0.00", color=Theme.GREEN,
                                            size=Theme.FONT_SIZE_XL,
                                            font_family=Theme.FONT_MONO,
                                            weight=ft.FontWeight.BOLD)

    def _stat_card(self, label: str, value_widget: ft.Text) -> ft.Control:
        """Build a single stat card for the header bar.

        Args:
            label: Stat label.
            value_widget: The ft.Text widget showing the value.

        Returns:
            A ft.Container styled as a stat card.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(label, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                            weight=ft.FontWeight.W_600),
                    value_widget,
                ],
                spacing=2,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_MD,
            border=ft.border.all(1, Theme.BORDER),
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            expand=True,
        )

    def _build_header(self) -> ft.Control:
        """Build the top stats bar with symbol selector.

        Returns:
            A ft.Row with stat cards and symbol dropdown.
        """
        symbol_dd = ft.Dropdown(
            label=Labels.LABEL_SYMBOL_SELECTOR,
            options=[ft.dropdown.Option(s) for s in ["BTC/USDT", "ETH/USDT"]],
            value=self._symbol,
            bgcolor=Theme.BG_CARD, color=Theme.TEXT_PRIMARY,
            border_color=Theme.BORDER, focused_border_color=Theme.BORDER_ACCENT,
            label_style=ft.TextStyle(color=Theme.TEXT_MUTED, size=11),
            text_style=ft.TextStyle(font_family=Theme.FONT_MONO, size=13,
                                    weight=ft.FontWeight.BOLD),
            border_radius=Theme.RADIUS_MD,
            width=160, height=48,
            on_change=self._on_symbol_change,
        )
        return ft.Row(
            controls=[
                symbol_dd,
                self._stat_card(Labels.STAT_TRADES, self._stat_trades),
                self._stat_card(Labels.STAT_VOLUME, self._stat_volume),
                self._stat_card(Labels.STAT_VWAP, self._stat_vwap),
            ],
            spacing=10,
        )

    def _refresh_stats(self) -> None:
        """Update the header stat values from the engine."""
        report = self._engine.session_report()
        self._stat_trades.value = str(report["total_trades"])
        self._stat_volume.value = f"{report['total_volume']:.4f}"
        self._stat_vwap.value = f"{report['vwap']:,.2f}"

    def build(self) -> ft.Control:
        """Build and return the trading tab layout.

        Returns:
            A ft.Column with header and three-panel layout.
        """
        self._book_panel.refresh(self._symbol)
        self._trade_feed.refresh()
        self._refresh_stats()

        self._page.run_task(self._refresh_loop)

        return ft.Column(
            controls=[
                self._build_header(),
                ft.Row(
                    controls=[
                        ft.Container(self._book_panel.build(), expand=3),
                        ft.Container(self._order_form.build(), expand=3),
                        ft.Container(self._trade_feed.build(), expand=2),
                    ],
                    expand=True,
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ],
            expand=True,
            spacing=12,
        )

    def _on_symbol_change(self, e: ft.ControlEvent) -> None:
        """Switch the displayed symbol.

        Args:
            e: The dropdown change event.
        """
        self._symbol = e.control.value
        self._book_panel.refresh(self._symbol)
        self._page.update()

    async def _refresh_loop(self) -> None:
        """Refresh book, feed and stats every 2 seconds."""
        while True:
            await asyncio.sleep(2)
            self._book_panel.refresh(self._symbol)
            self._trade_feed.refresh()
            self._refresh_stats()
            try:
                self._page.update()
            except Exception:
                break
