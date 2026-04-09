"""CryptoFlowApp — root Flet application with sidebar navigation."""

import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.views.trading_view import TradingView
from ui.views.orders_view import OrdersView
from ui.views.traders_view import TradersView
from ui.views.report_view import ReportView
from ui.components.theme import Theme
from ui.components.labels import Labels


class CryptoFlowApp:
    """Configures the Flet page with sidebar nav and wires all views."""

    def __init__(self, engine: MatchingEngine) -> None:
        """Initialize the application with a MatchingEngine.

        Args:
            engine: The MatchingEngine that backs all views.
        """
        self._engine: MatchingEngine = engine
        self._current_index: int = 0
        self._content_area: ft.Container = ft.Container(expand=True)
        self._nav_buttons: list[ft.Control] = []

    def build(self, page: ft.Page) -> None:
        """Configure the page and attach sidebar + content area.

        Args:
            page: The Flet Page provided by ft.app().
        """
        page.title = Labels.APP_TITLE
        page.theme_mode = ft.ThemeMode.DARK
        page.bgcolor = Theme.BG_PRIMARY
        page.padding = 0
        page.window_width = 1400
        page.window_height = 860
        page.fonts = {"mono": "monospace"}

        self._page = page
        self._views = [
            TradingView(self._engine, page),
            OrdersView(self._engine, page),
            TradersView(self._engine),
            ReportView(self._engine),
        ]
        self._nav_labels = [
            (Labels.NAV_TRADING,  ft.icons.SHOW_CHART),
            (Labels.NAV_ORDERS,   ft.icons.LIST_ALT_OUTLINED),
            (Labels.NAV_TRADERS,  ft.icons.PEOPLE_OUTLINE),
            (Labels.NAV_REPORT,   ft.icons.ASSESSMENT_OUTLINED),
        ]

        sidebar = self._build_sidebar()
        self._switch_view(0)

        page.add(
            ft.Row(
                controls=[sidebar, self._content_area],
                expand=True,
                spacing=0,
            )
        )

    def _build_sidebar(self) -> ft.Control:
        """Build the fixed left navigation sidebar.

        Returns:
            A ft.Container with logo, nav buttons and footer.
        """
        logo = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text("CF", color="#ffffff", size=14, weight=ft.FontWeight.BOLD),
                                bgcolor=Theme.BLUE,
                                border_radius=6,
                                width=32, height=32,
                                alignment=ft.alignment.center,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(Labels.APP_TITLE, color=Theme.TEXT_PRIMARY,
                                            size=13, weight=ft.FontWeight.BOLD),
                                    ft.Text(Labels.APP_SUBTITLE, color=Theme.TEXT_MUTED,
                                            size=9),
                                ],
                                spacing=0,
                            ),
                        ],
                        spacing=10,
                    ),
                ],
            ),
            padding=ft.padding.symmetric(horizontal=16, vertical=20),
            border=ft.border.only(bottom=ft.BorderSide(1, Theme.BORDER)),
        )

        self._nav_buttons = [
            self._nav_btn(label, icon, i)
            for i, (label, icon) in enumerate(self._nav_labels)
        ]

        live_badge = ft.Container(
            content=ft.Text(Labels.STAT_LIVE, color=Theme.GREEN, size=9,
                            weight=ft.FontWeight.BOLD),
            padding=ft.padding.symmetric(horizontal=10, vertical=6),
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    logo,
                    ft.Container(
                        content=ft.Column(controls=self._nav_buttons, spacing=2),
                        padding=ft.padding.symmetric(horizontal=8, vertical=12),
                        expand=True,
                    ),
                    ft.Container(
                        content=live_badge,
                        border=ft.border.only(top=ft.BorderSide(1, Theme.BORDER)),
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            width=200,
            bgcolor=Theme.BG_SECONDARY,
            border=ft.border.only(right=ft.BorderSide(1, Theme.BORDER)),
            expand=False,
        )

    def _nav_btn(self, label: str, icon: str, index: int) -> ft.Control:
        """Build a single navigation button.

        Args:
            label: Display text.
            icon: Flet icon name.
            index: View index this button activates.

        Returns:
            A ft.Container acting as a nav button.
        """
        is_active = index == self._current_index

        def on_click(_: ft.ControlEvent, idx: int = index) -> None:
            self._switch_view(idx)

        return ft.Container(
            key=f"nav_{index}",
            content=ft.Row(
                controls=[
                    ft.Icon(icon, color=Theme.BLUE if is_active else Theme.TEXT_MUTED, size=16),
                    ft.Text(label,
                            color=Theme.TEXT_PRIMARY if is_active else Theme.TEXT_SECONDARY,
                            size=12,
                            weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.NORMAL),
                ],
                spacing=10,
            ),
            padding=ft.padding.symmetric(horizontal=12, vertical=10),
            border_radius=Theme.RADIUS_MD,
            bgcolor=Theme.BG_ELEVATED if is_active else None,
            border=ft.border.all(1, Theme.BORDER_ACCENT) if is_active else None,
            on_click=on_click,
            ink=True,
        )

    def _switch_view(self, index: int) -> None:
        """Switch the main content area to the selected view.

        Args:
            index: Index of the view to display.
        """
        self._current_index = index
        self._content_area.content = ft.Container(
            content=self._views[index].build(),
            expand=True,
            padding=20,
            bgcolor=Theme.BG_PRIMARY,
        )

        # Rebuild nav buttons to reflect active state
        if self._nav_buttons:
            for i, (label, icon) in enumerate(self._nav_labels):
                btn = self._nav_buttons[i]
                is_active = i == index
                row = btn.content
                row.controls[0].color = Theme.BLUE if is_active else Theme.TEXT_MUTED
                row.controls[1].color = Theme.TEXT_PRIMARY if is_active else Theme.TEXT_SECONDARY
                row.controls[1].weight = ft.FontWeight.W_600 if is_active else ft.FontWeight.NORMAL
                btn.bgcolor = Theme.BG_ELEVATED if is_active else None
                btn.border = ft.border.all(1, Theme.BORDER_ACCENT) if is_active else None

        try:
            self._page.update()
        except Exception:
            pass
