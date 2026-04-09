"""Centralized theme constants and text style factories for CryptoFlow DEX UI."""

import flet as ft


class Theme:
    """Color palette, spacing and typography constants for the dark trading UI.

    This class is never instantiated — use class-level attributes directly.
    """

    # Backgrounds — deep navy/charcoal hierarchy
    BG_PRIMARY: str = "#080c14"
    BG_SECONDARY: str = "#0e1420"
    BG_CARD: str = "#131a28"
    BG_ELEVATED: str = "#1a2235"
    BG_INPUT: str = "#0e1420"
    BG_HOVER: str = "#1e2a3d"

    # Accent borders
    BORDER: str = "#1e2d45"
    BORDER_ACCENT: str = "#2563eb"

    # Semantic colors
    GREEN: str = "#00d97e"
    GREEN_DIM: str = "#00d97e22"
    RED: str = "#f0455a"
    RED_DIM: str = "#f0455a22"
    YELLOW: str = "#f5a623"
    BLUE: str = "#2563eb"
    BLUE_DIM: str = "#2563eb22"

    # Text
    TEXT_PRIMARY: str = "#e2e8f0"
    TEXT_SECONDARY: str = "#94a3b8"
    TEXT_MUTED: str = "#475569"
    TEXT_ACCENT: str = "#60a5fa"

    # Typography
    FONT_MONO: str = "monospace"
    FONT_SIZE_XS: int = 10
    FONT_SIZE_SM: int = 12
    FONT_SIZE_MD: int = 13
    FONT_SIZE_LG: int = 15
    FONT_SIZE_XL: int = 18
    FONT_SIZE_2XL: int = 22

    # Spacing / radius
    RADIUS_SM: int = 4
    RADIUS_MD: int = 8
    RADIUS_LG: int = 12

    @staticmethod
    def price_style(color: str | None = None) -> ft.TextStyle:
        """Return a TextStyle for price values.

        Args:
            color: Override color; defaults to TEXT_PRIMARY.

        Returns:
            A configured ft.TextStyle.
        """
        return ft.TextStyle(
            size=Theme.FONT_SIZE_MD,
            font_family=Theme.FONT_MONO,
            color=color or Theme.TEXT_PRIMARY,
            weight=ft.FontWeight.W_600,
            letter_spacing=0.3,
        )

    @staticmethod
    def quantity_style() -> ft.TextStyle:
        """Return a TextStyle for quantity values.

        Returns:
            A configured ft.TextStyle.
        """
        return ft.TextStyle(
            size=Theme.FONT_SIZE_SM,
            font_family=Theme.FONT_MONO,
            color=Theme.TEXT_SECONDARY,
        )

    @staticmethod
    def label_style() -> ft.TextStyle:
        """Return a TextStyle for field labels.

        Returns:
            A configured ft.TextStyle.
        """
        return ft.TextStyle(
            size=Theme.FONT_SIZE_XS,
            color=Theme.TEXT_MUTED,
            weight=ft.FontWeight.W_500,
            letter_spacing=0.8,
        )

    @staticmethod
    def title_style() -> ft.TextStyle:
        """Return a TextStyle for section titles.

        Returns:
            A configured ft.TextStyle.
        """
        return ft.TextStyle(
            size=Theme.FONT_SIZE_LG,
            color=Theme.TEXT_PRIMARY,
            weight=ft.FontWeight.BOLD,
            letter_spacing=0.2,
        )

    @staticmethod
    def mono_style(color: str | None = None, size: int | None = None) -> ft.TextStyle:
        """Return a monospace TextStyle for data display.

        Args:
            color: Override color.
            size: Override font size.

        Returns:
            A configured ft.TextStyle.
        """
        return ft.TextStyle(
            size=size or Theme.FONT_SIZE_SM,
            font_family=Theme.FONT_MONO,
            color=color or Theme.TEXT_PRIMARY,
        )
