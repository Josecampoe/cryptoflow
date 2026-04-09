"""TradersView — grid of trader cards with summary stats."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.trader_card import TraderCard
from ui.components.theme import Theme
from ui.components.labels import Labels


class TradersView:
    """Renders a grid of TraderCard widgets with a summary header."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize TradersView.

        Args:
            engine: The MatchingEngine dependency.
        """
        self._engine: MatchingEngine = engine

    def build(self) -> ft.Control:
        """Build and return the traders tab layout.

        Returns:
            A ft.Column containing the header and trader cards.
        """
        traders = self._engine.get_all_traders()
        cards = [TraderCard(t, self._engine.trade_log).build() for t in traders]

        total_balance = sum(t.balance for t in traders)
        total_orders = sum(t.own_orders.length() for t in traders)

        summary_row = ft.Row(
            controls=[
                self._summary_chip(Labels.STAT_TRADERS, str(len(traders)), Theme.BLUE),
                self._summary_chip(Labels.STAT_VOLUME,
                                   f"{self._engine.trade_log.total_volume():.4f}",
                                   Theme.GREEN),
                self._summary_chip(Labels.CARD_OPEN_ORDERS, str(total_orders), Theme.YELLOW),
            ],
            spacing=10,
        )

        return ft.Column(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(Labels.TRADERS_TITLE, style=Theme.title_style()),
                        ft.Text(Labels.TRADERS_SUBTITLE, color=Theme.TEXT_MUTED,
                                size=Theme.FONT_SIZE_SM),
                    ],
                    spacing=2,
                ),
                summary_row,
                ft.Container(height=1, bgcolor=Theme.BORDER),
                ft.Row(controls=cards, wrap=True, spacing=16, run_spacing=16),
            ],
            spacing=16,
            expand=True,
        )

    def _summary_chip(self, label: str, value: str, color: str) -> ft.Control:
        """Build a small summary chip.

        Args:
            label: Chip label.
            value: Chip value.
            color: Accent color.

        Returns:
            A ft.Container styled as a chip.
        """
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(label, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS),
                    ft.Text(value, color=color, size=Theme.FONT_SIZE_SM,
                            font_family=Theme.FONT_MONO, weight=ft.FontWeight.BOLD),
                ],
                spacing=8,
            ),
            bgcolor=f"{color}15",
            border=ft.border.all(1, f"{color}44"),
            border_radius=Theme.RADIUS_MD,
            padding=ft.padding.symmetric(horizontal=12, vertical=6),
        )
