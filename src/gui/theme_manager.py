"""
Theme management for the PyQt6 UI (stub — full implementation M10).

Provides :class:`ThemeManager` with light/dark palette helpers.
"""
import logging
from typing import Dict, Any, Optional

from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPalette, QColor

logger = logging.getLogger(__name__)

LIGHT_PALETTE: Dict[str, str] = {
    "background": "#ffffff",
    "foreground": "#000000",
    "accent": "#0078d4",
    "border": "#cccccc",
}

DARK_PALETTE: Dict[str, str] = {
    "background": "#1e1e1e",
    "foreground": "#d4d4d4",
    "accent": "#569cd6",
    "border": "#3e3e3e",
}


class ThemeManager:
    """Manages application-level theming (stub — full implementation M10).

    Example::

        tm = ThemeManager()
        tm.apply_theme("dark")
    """

    _THEMES: Dict[str, Dict[str, str]] = {
        "light": LIGHT_PALETTE,
        "dark": DARK_PALETTE,
    }

    def __init__(self) -> None:
        self._current_theme = "light"

    @property
    def current_theme(self) -> str:
        """Return the active theme name."""
        return self._current_theme

    def apply_theme(self, theme_name: str) -> None:
        """Apply a named theme to the running QApplication.

        Args:
            theme_name: ``"light"`` or ``"dark"``.
        """
        if theme_name not in self._THEMES:
            logger.warning("Unknown theme: %s", theme_name)
            return
        self._current_theme = theme_name
        logger.warning("ThemeManager.apply_theme: full implementation deferred to M10")

    def get_palette(self) -> Dict[str, str]:
        """Return the colour dict for the active theme."""
        return self._THEMES.get(self._current_theme, LIGHT_PALETTE)

    def get_colour(self, key: str) -> str:
        """Return one colour value by *key* from the active theme.

        Args:
            key: Colour key, e.g. ``"background"``.

        Returns:
            Hex colour string, or ``"#000000"`` if key not found.
        """
        return self.get_palette().get(key, "#000000")


# Module-level singleton
theme_manager = ThemeManager()
