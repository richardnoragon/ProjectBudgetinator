"""Preferences management functionality.

Provides :class:`PreferencesManager` (pure data model — no GUI dependency)
and :class:`PreferencesDialog` (PyQt6 stub — full implementation in M10).

All Tkinter widget code has been removed in M8.

Example::

    from core.preferences import PreferencesManager
    mgr = PreferencesManager()
    theme = mgr.get_preference("theme", "light")
"""

from __future__ import annotations

import logging

from utils.config_utils import get_app_directory, load_json_config, save_json_config

_log = logging.getLogger(__name__)


class PreferencesManager:
    """Manager class for handling application preferences.

    Example::

        mgr = PreferencesManager()
        mgr.set_preference("theme", "dark")
    """

    def __init__(self) -> None:
        """Initialise and immediately load the user configuration."""
        self.current_config: dict = self.load_config()

    def _get_default_config(self) -> dict:
        """Return the baseline default configuration.

        Returns:
            Dictionary with all expected preference keys at their defaults.
        """
        return {
            "theme": "light",
            "welcome_screen": True,
            "startup_diagnostic": "verbose",
            "window_positioning": self._get_default_window_positioning(),
        }

    def _get_default_window_positioning(self) -> dict:
        """Return default window-positioning sub-configuration.

        Returns:
            Nested dict describing position modes and defaults.
        """
        return {
            "main_window": {
                "mode": "center_screen",
                "custom_x": 100,
                "custom_y": 100,
                "last_position": {"x": 200, "y": 150, "width": 800, "height": 600},
                "remember_size": True,
                "default_size": {"width": 800, "height": 600},
            },
            "dialogs": {
                "horizontal_alignment": "center",
                "vertical_alignment": "center",
                "custom_offset": {"x": 0, "y": 0},
                "respect_screen_bounds": True,
                "cascade_multiple_dialogs": False,
            },
        }

    def _merge_window_positioning_config(
        self, config: dict, default_positioning: dict
    ) -> None:
        """Fill missing window-positioning keys from *default_positioning*.

        Args:
            config: The live user config dict (mutated in place).
            default_positioning: Reference defaults to fill gaps from.
        """
        if "window_positioning" not in config:
            config["window_positioning"] = default_positioning
            return

        for section, section_data in default_positioning.items():
            if section not in config["window_positioning"]:
                config["window_positioning"][section] = section_data
            elif isinstance(section_data, dict):
                for setting, default_val in section_data.items():
                    if setting not in config["window_positioning"][section]:
                        config["window_positioning"][section][setting] = default_val

    def load_config(self) -> dict:
        """Load the user configuration from disk.

        Returns the defaults if the file is missing or malformed.

        Returns:
            User configuration dict with all expected keys present.

        Example::

            config = PreferencesManager().load_config()
        """
        default_config = self._get_default_config()

        config = load_json_config("user.config.json")
        if not config:
            return default_config

        for key, value in default_config.items():
            if key not in config:
                config[key] = value
            elif key == "window_positioning" and isinstance(value, dict):
                self._merge_window_positioning_config(config, value)

        return config

    def save_config(self, config: dict) -> bool:
        """Persist *config* to disk.

        Args:
            config: Full configuration dict to save.

        Returns:
            ``True`` on success, ``False`` on error.

        Example::

            mgr.save_config({"theme": "dark", ...})
        """
        self.current_config = config
        return save_json_config("user.config.json", config)

    def get_preference(self, key: str, default: object = None) -> object:
        """Return the value of preference *key*.

        Args:
            key: Preference key.
            default: Value returned when the key is absent.

        Returns:
            Preference value or *default*.

        Example::

            theme = mgr.get_preference("theme", "light")
        """
        return self.current_config.get(key, default)

    def set_preference(self, key: str, value: object) -> bool:
        """Set preference *key* to *value* and persist.

        Args:
            key: Preference key.
            value: New value.

        Returns:
            ``True`` on successful save.

        Example::

            mgr.set_preference("theme", "dark")
        """
        self.current_config[key] = value
        return self.save_config(self.current_config)


class PreferencesDialog:
    """PyQt6 preferences dialog stub.

    .. note::
        Full implementation deferred to M10 (PyQt6 Template Editor + File
        Open).  For M8 the dialog logs a warning instead of showing UI.

    Example::

        dlg = PreferencesDialog(parent_widget)
    """

    def __init__(self, parent: object = None) -> None:
        """Initialise the preferences dialog stub.

        Args:
            parent: Optional parent :class:`QWidget`.
        """
        _log.warning(
            "PreferencesDialog is a stub; full PyQt6 implementation in M10."
        )
        self.parent = parent
        self.prefs_manager = PreferencesManager()
        self.current_config = self.prefs_manager.load_config()
