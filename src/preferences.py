"""Application-level preferences management.

Provides :class:`PreferencesManager` for reading / writing JSON config and
:class:`PreferencesDialog` as a PyQt6 stub (full implementation in M10).

All Tkinter code removed in M8.

Example::

    from preferences import PreferencesManager
    mgr = PreferencesManager()
    theme = mgr.load_config().get("theme", "light")
"""

from __future__ import annotations

import datetime
import json
import logging
import os
from pathlib import Path

_log = logging.getLogger(__name__)


class PreferencesManager:
    """Load, save and merge JSON user preferences.

    Example::

        mgr = PreferencesManager()
        config = mgr.load_config()
        config["theme"] = "dark"
        mgr.save_config(config)
    """

    def __init__(self) -> None:
        """Initialise path defaults."""
        self.user_home = str(Path.home())
        self.app_dir = os.path.join(self.user_home, "ProjectBudgetinator")
        self.config_dir = os.path.join(self.app_dir, "config")
        self.default_config: dict = {
            "theme": "light",
            "startup_diagnostic": "verbose",
            "welcome_screen": True,
            "default_file_location": str(Path.home()),
            "remember_last_location": False,
            "save_location": str(Path.home()),
        }

    def load_config(self, config_name: str = "user.config.json") -> dict:
        """Load a configuration file, migrating old keys if needed.

        Args:
            config_name: Filename within :attr:`config_dir`.

        Returns:
            Merged configuration dict.

        Example::

            config = mgr.load_config()
        """
        config_path = os.path.join(self.config_dir, config_name)
        try:
            with open(config_path, encoding="utf-8") as fh:
                config = json.load(fh)
            if "startup_diagnostics" in config:
                config["startup_diagnostic"] = config.pop("startup_diagnostics")
                self.save_config(config, config_name)
            for k, v in self.default_config.items():
                if k not in config:
                    config[k] = v
            self.save_config(config, config_name)
            return config
        except FileNotFoundError:
            return self.default_config.copy()
        except json.JSONDecodeError:
            self._backup_corrupted_config(config_path)
            return self.default_config.copy()

    def save_config(
        self, config_data: dict, config_name: str = "user.config.json"
    ) -> None:
        """Write *config_data* to disk.

        Args:
            config_data: Configuration dict.
            config_name: Filename within :attr:`config_dir`.

        Example::

            mgr.save_config({"theme": "dark"})
        """
        config_path = os.path.join(self.config_dir, config_name)
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, "w", encoding="utf-8") as fh:
            json.dump(config_data, fh, indent=4)

    def _backup_corrupted_config(self, config_path: str) -> None:
        """Rename a corrupt config file to a timestamped backup.

        Args:
            config_path: Absolute path to the corrupt file.
        """
        backup_name = (
            f"{os.path.basename(config_path)}.corrupted."
            f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        backup_path = os.path.join(os.path.dirname(config_path), backup_name)
        try:
            os.rename(config_path, backup_path)
        except OSError as exc:
            _log.warning("Could not backup corrupted config: %s", exc)

    def list_config_files(self) -> list[str]:
        """Return names of all *.config.json* files in :attr:`config_dir`.

        Returns:
            List of filenames (not full paths).

        Example::

            names = mgr.list_config_files()
        """
        if not os.path.isdir(self.config_dir):
            return []
        return [f for f in os.listdir(self.config_dir) if f.endswith(".config.json")]

    def merge_configs(self, config1: dict, config2: dict) -> dict:
        """Merge two configurations, with *config2* taking priority.

        Args:
            config1: Base configuration.
            config2: Overriding configuration.

        Returns:
            Merged dictionary.

        Example::

            merged = mgr.merge_configs(base_cfg, user_cfg)
        """
        merged = self.default_config.copy()
        merged.update(config1)
        merged.update(config2)
        return merged


class PreferencesDialog:
    """PyQt6 preferences dialog stub.

    .. note::
        Full implementation deferred to M10.  For M8 this stub logs
        a warning instead of showing the dialog.

    Example::

        dlg = PreferencesDialog(parent_widget)
    """

    def __init__(self, parent: object = None) -> None:
        """Initialise stub preferences dialog.

        Args:
            parent: Optional parent :class:`QWidget`.
        """
        _log.warning("PreferencesDialog is a stub; full PyQt6 implementation in M10.")
        self.parent = parent
        self.prefs_manager = PreferencesManager()
        self.current_config = self.prefs_manager.load_config()
