"""TradeFeed — compact real-time trade ticker with timestamps."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.theme import Theme
from ui.components.labels import Labels


class TradeFeed:
    """Renders the last 20 trades as a compact scrollable ticker."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize the TradeFeed.

        Args:
            engine: The MatchingEngine used to fetch recent trades.
        """
        self._engine: MatchingEngine = engine
        self._list_view: ft.ListView = ft.ListView(expand=True, spacing=2, auto_scroll=True)

    def _header(self) -> ft.Control:
        """Build the column header row.

        Returns:
            A ft.Container with column labels.
        """
        def col(text: str) -> ft.Container:
            return ft.Container(
                content=ft.Text(text, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                                weight=ft.FontWeight.W_600),
                expand=True,
            )
        return ft.Container(
            content=ft.Row(controls=[
                col(Labels.FEED_COL_PAR),
                col(Labels.FEED_COL_PRECIO),
                col(Labels.FEED_COL_CANT),
                col(Labels.FEED_COL_HORA),
            ], spacing=4),
            padding=ft.padding.symmetric(horizontal=10, vertical=6),
            border=ft.border.only(bottom=ft.BorderSide(1, Theme.BORDER)),
        )

    def refresh(self) -> None:
        """Rebuild the list with the latest 20 trades from the trade log."""
        trades = self._engine.trade_log.get_last_n(20)
        self._list_view.controls = [
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Text(trade.symbol, color=Theme.TEXT_ACCENT,
                                            size=Theme.FONT_SIZE_XS, weight=ft.FontWeight.W_600),
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(f"{trade.price:,.2f}", color=Theme.GREEN,
                                            size=Theme.FONT_SIZE_SM,
                                            font_family=Theme.FONT_MONO),
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(f"{trade.quantity:.4f}", color=Theme.TEXT_SECONDARY,
                                            size=Theme.FONT_SIZE_XS,
                                            font_family=Theme.FONT_MONO),
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(trade.timestamp.strftime("%H:%M:%S"),
                                            color=Theme.TEXT_MUTED,
                                            size=Theme.FONT_SIZE_XS,
                                            font_family=Theme.FONT_MONO),
                            expand=True,
                        ),
                    ],
                    spacing=4,
                ),
                padding=ft.padding.symmetric(horizontal=10, vertical=5),
                border_radius=Theme.RADIUS_SM,
                bgcolor=Theme.BG_ELEVATED,
            )
            for trade in trades
        ]

    def build(self) -> ft.Control:
        """Return the feed's root control.

        Returns:
            A ft.Container with the trade ticker.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(
                        content=ft.Text(Labels.TRADE_FEED_TITLE, style=Theme.title_style()),
                        padding=ft.padding.only(left=12, top=12, bottom=0),
                    ),
                    self._header(),
                    ft.Container(content=self._list_view, expand=True, padding=4),
                ],
                spacing=0,
                expand=True,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            expand=True,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
