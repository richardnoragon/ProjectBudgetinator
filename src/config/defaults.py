"""Default values for all user config keys (source of truth for first-run defaults).

These are the canonical §9.2 defaults used by ConfigReader.get_user_config() to fill
any missing keys when reading a user config file.  Update this dict (not callers) whenever
a new preference key is added.

Example::

    from src.config.defaults import DEFAULTS

    theme = DEFAULTS["theme"]          # "light"
    undo  = DEFAULTS["undo_depth"]     # 10
"""

from typing import Any

DEFAULTS: dict[str, Any] = {
    # --- Appearance ---
    "theme": "light",
    "startup_verbose": True,
    "show_welcome_back": True,
    # --- File paths ---
    "active_config": "",
    "default_open_path": "",
    "default_save_path": "",
    # --- Change highlighting ---
    "change_highlight": {
        "enabled": True,
        "depth": 3,
    },
    # --- History / undo ---
    "undo_depth": 10,
    "cascade_depth_limit": 5,
    # --- Locking ---
    "lock_timeout": 30,
    # --- Journal ---
    "journal_session_count": 0,
    # --- Localisation ---
    "language": "en",
    # --- Export behaviour ---
    "mismatch_export_mode": "always_ask",
    # --- Onboarding ---
    "onboarding_complete": False,
}
