"""TraderCard — rich trader summary card with PnL indicator."""

import flet as ft
from src.domain.trader import Trader
from src.structures.trade_log import TradeLog
from ui.components.theme import Theme
from ui.components.labels import Labels


class TraderCard:
    """Renders a detailed Card widget summarizing a trader's state."""

    def __init__(self, trader: Trader, trade_log: TradeLog) -> None:
        """Initialize the TraderCard.

        Args:
            trader: The Trader instance to display.
            trade_log: The global TradeLog used to compute PnL.
        """
        self._trader: Trader = trader
        self._trade_log: TradeLog = trade_log

    def _stat_row(self, label: str, value: str, color: str | None = None) -> ft.Control:
        """Build a label/value stat row.

        Args:
            label: Stat label.
            value: Stat value.
            color: Optional value color.

        Returns:
            A ft.Row with label and value.
        """
        return ft.Row(
            controls=[
                ft.Text(label, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                        weight=ft.FontWeight.W_500, expand=True),
                ft.Text(value, color=color or Theme.TEXT_PRIMARY,
                        size=Theme.FONT_SIZE_SM, font_family=Theme.FONT_MONO,
                        weight=ft.FontWeight.W_600),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

    def build(self) -> ft.Control:
        """Build and return the Card widget.

        Returns:
            A ft.Container styled as a trader card.
        """
        pnl = self._trader.get_pnl(self._trade_log)
        pnl_color = Theme.GREEN if pnl >= 0 else Theme.RED
        pnl_bg = Theme.GREEN_DIM if pnl >= 0 else Theme.RED_DIM
        portfolio_lines = [
            ft.Text(f"{sym}  {qty:+.4f}", color=Theme.TEXT_SECONDARY,
                    size=Theme.FONT_SIZE_XS, font_family=Theme.FONT_MONO)
            for sym, qty in self._trader.portfolio.items()
        ] or [ft.Text(Labels.CARD_NO_PORTFOLIO, color=Theme.TEXT_MUTED,
                      size=Theme.FONT_SIZE_XS)]

        # Avatar initials
        initials = self._trader.name[:2].upper()
        avatar = ft.Container(
            content=ft.Text(initials, color="#ffffff", size=14, weight=ft.FontWeight.BOLD),
            bgcolor=Theme.BLUE,
            border_radius=20,
            width=40, height=40,
            alignment=ft.alignment.center,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            avatar,
                            ft.Column(
                                controls=[
                                    ft.Text(self._trader.name, color=Theme.TEXT_PRIMARY,
                                            size=Theme.FONT_SIZE_LG, weight=ft.FontWeight.BOLD),
                                    ft.Text(self._trader.trader_id, color=Theme.TEXT_MUTED,
                                            size=Theme.FONT_SIZE_XS),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                        ],
                        spacing=12,
                    ),
                    ft.Container(height=1, bgcolor=Theme.BORDER),
                    self._stat_row(
                        Labels.CARD_BALANCE,
                        f"{self._trader.balance:,.2f} {Labels.CARD_USDT}",
                        Theme.TEXT_PRIMARY,
                    ),
                    self._stat_row(
                        Labels.CARD_OPEN_ORDERS,
                        str(self._trader.own_orders.length()),
                        Theme.TEXT_ACCENT,
                    ),
                    ft.Container(height=1, bgcolor=Theme.BORDER),
                    ft.Text(Labels.CARD_PORTFOLIO, color=Theme.TEXT_MUTED,
                            size=Theme.FONT_SIZE_XS, weight=ft.FontWeight.W_500),
                    ft.Column(controls=portfolio_lines, spacing=2),
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Text(Labels.CARD_PNL, color=pnl_color,
                                        size=Theme.FONT_SIZE_XS, weight=ft.FontWeight.W_600),
                                ft.Text(f"{pnl:+,.2f}", color=pnl_color,
                                        size=Theme.FONT_SIZE_MD, font_family=Theme.FONT_MONO,
                                        weight=ft.FontWeight.BOLD),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        bgcolor=pnl_bg,
                        border_radius=Theme.RADIUS_SM,
                        padding=ft.padding.symmetric(horizontal=10, vertical=6),
                    ),
                ],
                spacing=8,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            padding=16,
            width=260,
        )
