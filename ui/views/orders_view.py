"""OrdersView — active orders table with cancel and modify actions."""

from __future__ import annotations
import flet as ft
from src.engine.matching_engine import MatchingEngine
from src.models.order_status import OrderStatus
from ui.components.theme import Theme
from ui.components.labels import Labels
from ui.components.modify_dialog import ModifyDialog


class OrdersView:
    """Renders a styled DataTable of all active orders across all traders."""

    def __init__(self, engine: MatchingEngine, page: ft.Page) -> None:
        """Initialize OrdersView.

        Args:
            engine: The MatchingEngine dependency.
            page: The Flet page.
        """
        self._engine: MatchingEngine = engine
        self._page: ft.Page = page
        self._table: ft.DataTable = self._make_table()
        self._modify_dialog: ModifyDialog = ModifyDialog(engine, page, self._refresh)
        self._empty_msg: ft.Text = ft.Text(Labels.ORDERS_EMPTY, color=Theme.TEXT_MUTED,
                                            size=Theme.FONT_SIZE_MD)
        self._container: ft.Column = self._build_layout()

    def _build_layout(self) -> ft.Column:
        """Build the full layout container.

        Returns:
            A ft.Column with header and table.
        """
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(Labels.ORDERS_TITLE, style=Theme.title_style()),
                        ft.Container(expand=True),
                        ft.ElevatedButton(
                            Labels.BTN_REFRESH,
                            on_click=lambda _: self._refresh(),
                            bgcolor=Theme.BG_ELEVATED,
                            color=Theme.TEXT_SECONDARY,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=Theme.RADIUS_MD),
                                side=ft.BorderSide(1, Theme.BORDER),
                            ),
                            height=36,
                        ),
                    ],
                ),
                ft.Container(height=1, bgcolor=Theme.BORDER),
                ft.Container(
                    content=ft.Column(
                        controls=[self._table, self._empty_msg],
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    expand=True,
                    bgcolor=Theme.BG_CARD,
                    border_radius=Theme.RADIUS_LG,
                    border=ft.border.all(1, Theme.BORDER),
                    padding=0,
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                ),
            ],
            expand=True,
            spacing=12,
        )

    def _make_table(self) -> ft.DataTable:
        """Create the orders DataTable with styled column headers.

        Returns:
            A configured ft.DataTable.
        """
        headers = [
            Labels.COL_ORDER_ID, Labels.COL_TRADER, Labels.COL_SYMBOL,
            Labels.COL_SIDE, Labels.COL_PRICE, Labels.COL_QTY,
            Labels.COL_FILLED, Labels.COL_STATUS, Labels.COL_ACTIONS,
        ]
        return ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text(h, color=Theme.TEXT_MUTED, size=Theme.FONT_SIZE_XS,
                                      weight=ft.FontWeight.W_600))
                for h in headers
            ],
            rows=[],
            border=ft.border.only(bottom=ft.BorderSide(1, Theme.BORDER)),
            heading_row_color=Theme.BG_ELEVATED,
            data_row_color={"hovered": Theme.BG_HOVER},
            column_spacing=14,
            heading_row_height=38,
            data_row_min_height=36,
            data_row_max_height=36,
        )

    def _refresh(self) -> None:
        """Rebuild the table rows from current engine state."""
        rows: list[ft.DataRow] = []
        for trader in self._engine.get_all_traders():
            for order in trader.get_open_orders():
                if order.status in (OrderStatus.OPEN, OrderStatus.PARTIAL):
                    rows.append(self._make_row(order))
        self._table.rows = rows
        self._empty_msg.visible = len(rows) == 0
        self._page.update()

    def _status_badge(self, status: str) -> ft.Control:
        """Build a colored status badge.

        Args:
            status: Order status string.

        Returns:
            A ft.Container styled as a badge.
        """
        color_map = {
            "OPEN": Theme.BLUE,
            "PARTIAL": Theme.YELLOW,
        }
        color = color_map.get(status, Theme.TEXT_MUTED)
        return ft.Container(
            content=ft.Text(status, color=color, size=Theme.FONT_SIZE_XS,
                            weight=ft.FontWeight.W_600),
            bgcolor=f"{color}22",
            border_radius=4,
            padding=ft.padding.symmetric(horizontal=6, vertical=2),
        )

    def _make_row(self, order: object) -> ft.DataRow:
        """Build a DataRow for a single order.

        Args:
            order: The Order to render.

        Returns:
            A ft.DataRow with cancel and modify buttons.
        """
        side_color = Theme.GREEN if order.order_type.value == "BUY" else Theme.RED
        return ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(order.order_id[-8:], color=Theme.TEXT_MUTED,
                                    size=Theme.FONT_SIZE_XS, font_family=Theme.FONT_MONO)),
                ft.DataCell(ft.Text(order.trader_id, color=Theme.TEXT_ACCENT,
                                    size=Theme.FONT_SIZE_SM)),
                ft.DataCell(ft.Text(order.symbol, color=Theme.TEXT_PRIMARY,
                                    size=Theme.FONT_SIZE_SM, weight=ft.FontWeight.W_600)),
                ft.DataCell(ft.Container(
                    content=ft.Text(order.order_type.value, color=side_color,
                                    size=Theme.FONT_SIZE_XS, weight=ft.FontWeight.W_600),
                    bgcolor=f"{side_color}22",
                    border_radius=4,
                    padding=ft.padding.symmetric(horizontal=6, vertical=2),
                )),
                ft.DataCell(ft.Text(f"{order.price:,.2f}", font_family=Theme.FONT_MONO,
                                    size=Theme.FONT_SIZE_SM, color=Theme.TEXT_PRIMARY)),
                ft.DataCell(ft.Text(f"{order.quantity:.4f}", size=Theme.FONT_SIZE_SM,
                                    font_family=Theme.FONT_MONO, color=Theme.TEXT_PRIMARY)),
                ft.DataCell(ft.Text(f"{order.filled_quantity:.4f}", size=Theme.FONT_SIZE_SM,
                                    font_family=Theme.FONT_MONO, color=Theme.TEXT_MUTED)),
                ft.DataCell(self._status_badge(order.status.value)),
                ft.DataCell(ft.Row(controls=[
                    ft.IconButton(ft.icons.CLOSE_ROUNDED, icon_color=Theme.RED,
                                  icon_size=16, tooltip=Labels.TOOLTIP_CANCEL,
                                  on_click=lambda e, o=order: self._cancel(o)),
                    ft.IconButton(ft.icons.EDIT_ROUNDED, icon_color=Theme.TEXT_MUTED,
                                  icon_size=16, tooltip=Labels.TOOLTIP_MODIFY,
                                  on_click=lambda e, o=order: self._modify_dialog.open(o)),
                ], spacing=0)),
            ]
        )

    def _cancel(self, order: object) -> None:
        """Cancel the given order.

        Args:
            order: The Order to cancel.
        """
        try:
            self._engine.cancel_order(order.order_id, order.symbol)
            self._refresh()
        except Exception as ex:
            self._page.snack_bar = ft.SnackBar(ft.Text(str(ex), color="#fff"),
                                                bgcolor=Theme.RED)
            self._page.snack_bar.open = True
            self._page.update()

    def build(self) -> ft.Control:
        """Build and return the orders view.

        Returns:
            The ft.Column root control.
        """
        self._refresh()
        return self._container
