"""PlaceOrderForm — sleek order entry panel with buy/sell toggle."""

from __future__ import annotations
import uuid
from datetime import datetime
import flet as ft
from src.engine.matching_engine import MatchingEngine
from src.models.order import Order
from src.models.order_type import OrderType
from ui.components.theme import Theme
from ui.components.labels import Labels


class PlaceOrderForm:
    """Renders a professional order entry form with buy/sell color coding."""

    SYMBOLS: list[str] = ["BTC/USDT", "ETH/USDT"]

    def __init__(self, engine: MatchingEngine, page: ft.Page) -> None:
        """Initialize the form.

        Args:
            engine: The MatchingEngine to submit orders to.
            page: The Flet page (needed for SnackBar).
        """
        self._engine: MatchingEngine = engine
        self._page: ft.Page = page
        self._is_buy: bool = True
        self._is_limit: bool = True
        self._build_controls()

    def _input_field(self, label: str, value: str, width: int = 200) -> ft.TextField:
        """Create a styled TextField.

        Args:
            label: Field label.
            value: Default value.
            width: Field width.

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
            width=width, height=48,
            content_padding=ft.padding.symmetric(horizontal=12, vertical=8),
        )

    def _dropdown(self, label: str, options: list, value: str,
                  width: int = 200, on_change: callable = None) -> ft.Dropdown:
        """Create a styled Dropdown.

        Args:
            label: Dropdown label.
            options: List of ft.dropdown.Option.
            value: Default selected value.
            width: Dropdown width.
            on_change: Optional change callback.

        Returns:
            A configured ft.Dropdown.
        """
        return ft.Dropdown(
            label=label, options=options, value=value,
            bgcolor=Theme.BG_INPUT, color=Theme.TEXT_PRIMARY,
            border_color=Theme.BORDER, focused_border_color=Theme.BORDER_ACCENT,
            label_style=ft.TextStyle(color=Theme.TEXT_MUTED, size=11),
            text_style=ft.TextStyle(font_family=Theme.FONT_MONO, size=13),
            border_radius=Theme.RADIUS_MD,
            width=width, height=48,
            on_change=on_change,
        )

    def _build_controls(self) -> None:
        """Instantiate all form controls."""
        traders = self._engine.get_all_traders()
        self._dd_trader = self._dropdown(
            Labels.LABEL_TRADER,
            [ft.dropdown.Option(t.trader_id, t.name) for t in traders],
            traders[0].trader_id if traders else "",
        )
        self._dd_symbol = self._dropdown(
            Labels.LABEL_SYMBOL,
            [ft.dropdown.Option(s) for s in self.SYMBOLS],
            self.SYMBOLS[0], width=160,
        )
        self._dd_type = self._dropdown(
            Labels.LABEL_TYPE,
            [ft.dropdown.Option("LIMIT", Labels.TYPE_LIMIT),
             ft.dropdown.Option("MARKET", Labels.TYPE_MARKET)],
            "LIMIT", width=160,
            on_change=self._on_type_change,
        )
        self._tf_price = self._input_field(Labels.LABEL_PRICE, "67500")
        self._tf_qty = self._input_field(Labels.LABEL_QUANTITY, "0.1")
        self._btn_action = ft.ElevatedButton(
            Labels.BTN_BUY,
            on_click=self._on_submit,
            bgcolor=Theme.GREEN, color=Theme.BG_PRIMARY,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=Theme.RADIUS_MD),
                padding=ft.padding.symmetric(vertical=14),
                text_style=ft.TextStyle(size=14, weight=ft.FontWeight.BOLD),
            ),
            expand=True,
            height=48,
        )
        self._side_buy_btn = self._side_toggle_btn(Labels.SIDE_BUY, True)
        self._side_sell_btn = self._side_toggle_btn(Labels.SIDE_SELL, False)

    def _side_toggle_btn(self, label: str, is_buy: bool) -> ft.Container:
        """Build a buy/sell toggle button.

        Args:
            label: Button text.
            is_buy: True for buy side.

        Returns:
            A ft.Container styled as a toggle button.
        """
        active = self._is_buy == is_buy
        color = Theme.GREEN if is_buy else Theme.RED
        return ft.Container(
            content=ft.Text(label, color=color if active else Theme.TEXT_MUTED,
                            size=12, weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.CENTER),
            bgcolor=f"{color}22" if active else Theme.BG_INPUT,
            border=ft.border.all(1, color if active else Theme.BORDER),
            border_radius=Theme.RADIUS_MD,
            padding=ft.padding.symmetric(vertical=10),
            expand=True,
            on_click=lambda e, b=is_buy: self._set_side(b),
            ink=True,
        )

    def _set_side(self, is_buy: bool) -> None:
        """Switch between buy and sell mode.

        Args:
            is_buy: True to switch to buy mode.
        """
        self._is_buy = is_buy
        buy_active = is_buy
        sell_active = not is_buy

        self._side_buy_btn.bgcolor = f"{Theme.GREEN}22" if buy_active else Theme.BG_INPUT
        self._side_buy_btn.border = ft.border.all(1, Theme.GREEN if buy_active else Theme.BORDER)
        self._side_buy_btn.content.color = Theme.GREEN if buy_active else Theme.TEXT_MUTED

        self._side_sell_btn.bgcolor = f"{Theme.RED}22" if sell_active else Theme.BG_INPUT
        self._side_sell_btn.border = ft.border.all(1, Theme.RED if sell_active else Theme.BORDER)
        self._side_sell_btn.content.color = Theme.RED if sell_active else Theme.TEXT_MUTED

        self._btn_action.text = Labels.BTN_BUY if is_buy else Labels.BTN_SELL
        self._btn_action.bgcolor = Theme.GREEN if is_buy else Theme.RED
        self._page.update()

    def _on_type_change(self, e: ft.ControlEvent) -> None:
        """Disable price field when MARKET is selected.

        Args:
            e: The change event.
        """
        self._is_limit = (self._dd_type.value == "LIMIT")
        self._tf_price.disabled = not self._is_limit
        self._tf_price.update()

    def _on_submit(self, e: ft.ControlEvent) -> None:
        """Validate and submit the order to the engine.

        Args:
            e: The click event.
        """
        try:
            trader_id = self._dd_trader.value or ""
            symbol = self._dd_symbol.value or ""
            side = OrderType.BUY if self._is_buy else OrderType.SELL
            qty = float(self._tf_qty.value or "0")

            if self._dd_type.value == "MARKET":
                trades = self._engine.submit_market_order(trader_id, side, symbol, qty)
                msg = Labels.MSG_MARKET_FILLED.format(n=len(trades))
            else:
                price = float(self._tf_price.value or "0")
                order = Order(
                    order_id=f"ORD-{uuid.uuid4().hex[:8]}",
                    trader_id=trader_id, symbol=symbol,
                    order_type=side, price=price, quantity=qty,
                    timestamp=datetime.utcnow(),
                )
                trades = self._engine.submit_order(order)
                msg = Labels.MSG_LIMIT_PLACED.format(n=len(trades))

            self._show_snack(msg, Theme.GREEN)
        except Exception as ex:
            self._show_snack(str(ex), Theme.RED)

    def _show_snack(self, message: str, color: str) -> None:
        """Display a SnackBar notification.

        Args:
            message: Text to display.
            color: Background color.
        """
        self._page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=Theme.BG_PRIMARY, weight=ft.FontWeight.W_600),
            bgcolor=color,
            duration=3000,
        )
        self._page.snack_bar.open = True
        self._page.update()

    def build(self) -> ft.Control:
        """Return the form's root control.

        Returns:
            A ft.Container with the full order form.
        """
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(Labels.FORM_TITLE, style=Theme.title_style()),
                    ft.Container(height=1, bgcolor=Theme.BORDER),
                    ft.Row(controls=[self._side_buy_btn, self._side_sell_btn], spacing=8),
                    ft.Row(controls=[self._dd_trader, self._dd_symbol], spacing=8),
                    ft.Row(controls=[self._dd_type], spacing=8),
                    self._tf_price,
                    self._tf_qty,
                    self._btn_action,
                ],
                spacing=10,
                expand=True,
            ),
            bgcolor=Theme.BG_CARD,
            border_radius=Theme.RADIUS_LG,
            border=ft.border.all(1, Theme.BORDER),
            padding=16,
            expand=True,
        )
