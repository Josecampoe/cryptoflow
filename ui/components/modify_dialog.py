"""ModifyDialog — styled AlertDialog for modifying an order."""

from __future__ import annotations
import flet as ft
from src.engine.matching_engine import MatchingEngine
from ui.components.theme import Theme
from ui.components.labels import Labels


class ModifyDialog:
    """Builds and opens a styled AlertDialog to modify an existing order."""

    def __init__(self, engine: MatchingEngine, page: ft.Page, on_done: callable) -> None:
        """Initialize the ModifyDialog.

        Args:
            engine: The MatchingEngine used to apply the modification.
            page: The Flet page for dialog attachment.
            on_done: Callback invoked after a successful modification.
        """
        self._engine: MatchingEngine = engine
        self._page: ft.Page = page
        self._on_done: callable = on_done

    def _field(self, label: str, value: str) -> ft.TextField:
        """Create a styled input field.

        Args:
            label: Field label.
            value: Default value.

        Returns:
            A configured ft.TextField.
        """
        return ft.TextField(
            label=label, value=value,
            bgcolor=Theme.BG_INPUT, color=Theme.TEXT_PRIMARY,
            border_color=Theme.BORDER, focused_border_color=Theme.BORDER_ACCENT,
            label_style=ft.TextStyle(color=Theme.TEXT_MUTED, size=11),
            text_style=ft.TextStyle(font_family=Theme.FONT_MONO, size=13),
            border_radius=Theme.RADIUS_MD,
        )

    def open(self, order: object) -> None:
        """Open the dialog pre-filled with the order's current values.

        Args:
            order: The Order to modify.
        """
        tf_price = self._field(Labels.DIALOG_NEW_PRICE, str(order.price))
        tf_qty = self._field(Labels.DIALOG_NEW_QTY, str(order.quantity))

        dialog = ft.AlertDialog(
            title=ft.Text(Labels.DIALOG_MODIFY_TITLE, color=Theme.TEXT_PRIMARY,
                          weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column(controls=[tf_price, tf_qty], spacing=12, tight=True),
                bgcolor=Theme.BG_SECONDARY,
                padding=8,
            ),
            bgcolor=Theme.BG_SECONDARY,
            shape=ft.RoundedRectangleBorder(radius=Theme.RADIUS_LG),
            actions=[
                ft.ElevatedButton(
                    Labels.BTN_CONFIRM,
                    on_click=lambda _: self._confirm(dialog, order, tf_price, tf_qty),
                    bgcolor=Theme.BLUE, color="#ffffff",
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6)),
                ),
                ft.TextButton(
                    Labels.BTN_CANCEL,
                    on_click=lambda _: self._close(dialog),
                    style=ft.ButtonStyle(color=Theme.TEXT_MUTED),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._page.dialog = dialog
        dialog.open = True
        self._page.update()

    def _confirm(self, dialog: ft.AlertDialog, order: object,
                 tf_price: ft.TextField, tf_qty: ft.TextField) -> None:
        """Apply the modification and close the dialog.

        Args:
            dialog: The open AlertDialog to close.
            order: The Order being modified.
            tf_price: TextField containing the new price.
            tf_qty: TextField containing the new quantity.
        """
        try:
            self._engine.modify_order(order.order_id, order.symbol,
                                      float(tf_price.value), float(tf_qty.value))
            dialog.open = False
            self._on_done()
        except Exception as ex:
            self._page.snack_bar = ft.SnackBar(
                ft.Text(str(ex), color="#fff"), bgcolor=Theme.RED)
            self._page.snack_bar.open = True
            self._page.update()

    def _close(self, dialog: ft.AlertDialog) -> None:
        """Close the dialog without changes.

        Args:
            dialog: The AlertDialog to close.
        """
        dialog.open = False
        self._page.update()
