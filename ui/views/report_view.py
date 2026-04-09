"""ReportView — session statistics with metric cards and trade table."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.theme import Theme
from ui.components.labels import Labels


class ReportView:
    """Renders a session report with metric cards and a recent trades table."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize ReportView.

        Args:
            engine: The MatchingEngine dependency.
        """
        self._engine: MatchingEngine = engine
        self._metrics_row: ft.Row = ft.Row(controls=[], spacing=12)
        self._traders_col: ft.Column = ft.Column(controls=[], spacing=6)
        self._trades_col: ft.Column = ft.Column(controls=[], spacing=4)

    def _metric_card(self, label: str, value: str, color: str) -> ft.Control:
        """Build a metric card widget.

        Args:
            label: Metric label.
            value: Metric value string.
            color: Accent color.

        Returns:
            A ft.Container styled as a metric card.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(label, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                            weight=ft.FontWeight.W_600),
                    ft.Text(value, color=color, size=Theme.FONT_SIZE_2XL,
                            font_family=Theme.FONT_MONO, weight=ft.FontWeight.BOLD),
                ],
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            padding=ft.padding.symmetric(horizontal=20, vertical=14),
            expand=True,
        )

    def _generate(self, _: ft.ControlEvent) -> None:
        """Fetch the session report and populate all sections.

        Args:
            _: The click event (unused).
        """
        report = self._engine.session_report()

        self._metrics_row.controls = [
            self._metric_card(Labels.REPORT_TOTAL_TRADES,
                              str(report["total_trades"]), Theme.BLUE),
            self._metric_card(Labels.REPORT_TOTAL_VOLUME,
                              f"{report['total_volume']:.4f}", Theme.TEXT_PRIMARY),
            self._metric_card(Labels.REPORT_VWAP,
                              f"{report['vwap']:,.2f}", Theme.GREEN),
            self._metric_card(Labels.REPORT_SYMBOLS,
                              "  ".join(report["symbols_traded"]), Theme.YELLOW),
        ]

        self._traders_col.controls = [
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Text(t["name"], color=Theme.TEXT_ACCENT, size=Theme.FONT_SIZE_SM,
                                weight=ft.FontWeight.W_600, expand=2),
                        ft.Text(f"{t['balance']:,.2f} USDT", color=Theme.TEXT_PRIMARY,
                                size=Theme.FONT_SIZE_SM, font_family=Theme.FONT_MONO,
                                expand=2),
                        ft.Text(f"{Labels.REPORT_OPEN_ORDERS}: {t['open_orders_count']}",
                                color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS, expand=1),
                    ],
                ),
                bgcolor=Theme.BG_ELEVATED,
                border_radius=Theme.RADIUS_SM,
                padding=ft.padding.symmetric(horizontal=12, vertical=8),
            )
            for t in report["traders"]
        ]

        self._trades_col.controls = [
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Text(tr["symbol"], color=Theme.TEXT_ACCENT,
                                size=Theme.FONT_SIZE_XS, weight=ft.FontWeight.W_600,
                                expand=1),
                        ft.Text(f"{tr['price']:,.2f}", color=Theme.GREEN,
                                size=Theme.FONT_SIZE_SM, font_family=Theme.FONT_MONO,
                                expand=2),
                        ft.Text(f"× {tr['quantity']:.4f}", color=Theme.TEXT_SECONDARY,
                                size=Theme.FONT_SIZE_SM, font_family=Theme.FONT_MONO,
                                expand=2),
                        ft.Text(f"{tr['price'] * tr['quantity']:,.2f} USDT",
                                color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                                font_family=Theme.FONT_MONO, expand=2),
                    ],
                ),
                bgcolor=Theme.BG_ELEVATED,
                border_radius=Theme.RADIUS_SM,
                padding=ft.padding.symmetric(horizontal=12, vertical=8),
            )
            for tr in report["recent_trades"]
        ]

        self._metrics_row.update()
        self._traders_col.update()
        self._trades_col.update()

    def _section(self, title: str, content: ft.Control) -> ft.Control:
        """Wrap content in a labeled section card.

        Args:
            title: Section title.
            content: The content control.

        Returns:
            A ft.Container styled as a section.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(title, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                            weight=ft.FontWeight.W_600),
                    ft.Container(height=1, bgcolor=Theme.BORDER),
                    content,
                ],
                spacing=8,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            padding=16,
        )

    def build(self) -> ft.Control:
        """Build and return the report view.

        Returns:
            A ft.Column with the generate button and report sections.
        """
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text(Labels.REPORT_TITLE, style=Theme.title_style()),
                                ft.Text(Labels.REPORT_SUBTITLE, color=Theme.TEXT_MUTED,
                                        size=Theme.FONT_SIZE_SM),
                            ],
                            spacing=2, expand=True,
                        ),
                        ft.ElevatedButton(
                            Labels.BTN_GENERATE,
                            on_click=self._generate,
                            bgcolor=Theme.BLUE, color="#ffffff",
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=Theme.RADIUS_MD),
                                padding=ft.padding.symmetric(horizontal=20, vertical=12),
                                text_style=ft.TextStyle(size=13, weight=ft.FontWeight.W_600),
                            ),
                            height=44,
                        ),
                    ],
                ),
                ft.Container(height=1, bgcolor=Theme.BORDER),
                self._metrics_row,
                self._section(Labels.REPORT_BALANCES_TITLE, self._traders_col),
                self._section(Labels.REPORT_RECENT_TITLE, self._trades_col),
            ],
            spacing=16,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )
