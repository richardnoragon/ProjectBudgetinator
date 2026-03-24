"""ConfigReader: JSON configuration file reader for ProjectBudgetinator.

Reads application, user, and accounts configuration files.
All file I/O routes through src.utils.centralized_file_operations.

Full implementation in M4 (config modules milestone). Canonical import form:
    from src.config.config_reader import ConfigReader
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


class ConfigReader:
    """Reads application and user configuration from JSON files.

    All file reads route through ``centralized_file_operations.py`` (§7.1).
    Raises ``ConfigError`` on missing or corrupt files; raises ``SecurityError``
    when ``accounts.json`` is absent.

    Full implementation provided in M4.
    """

    def read_config(self, path: Path) -> dict[str, Any]:
        """Read a JSON config file and return its contents as a dict.

        Args:
            path: Absolute path to the JSON config file.

        Returns:
            Parsed config dict.

        Raises:
            ConfigError: If the file is missing or cannot be parsed.

        Example::

            reader = ConfigReader()
            cfg = reader.read_config(Path("/app/config/user.config.json"))
        """
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub

    def read_accounts(self, path: Path) -> list[dict[str, Any]]:
        """Read accounts.json and return the list of account dicts.

        This is the sole entry point for reading account data (§7.1).

        Args:
            path: Absolute path to ``accounts.json``.

        Returns:
            List of account record dicts.

        Raises:
            SecurityError: If ``accounts.json`` is missing (not ConfigError).

        Example::

            reader = ConfigReader()
            accounts = reader.read_accounts(Path("/app/config/accounts.json"))
        """
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub

    def get_user_config(self, username: str, config_dir: Path) -> dict[str, Any]:
        """Return per-user config, merging missing keys from DEFAULTS.

        Reads ``user_<username>.config.json`` from *config_dir* and fills any
        missing keys with values from ``src.config.defaults.DEFAULTS``.

        Args:
            username: The authenticated username.
            config_dir: Directory containing per-user config files.

        Returns:
            Merged config dict with all known keys guaranteed to be present.

        Raises:
            ConfigError: If the user config file is corrupt.

        Example::

            reader = ConfigReader()
            cfg = reader.get_user_config("alice", Path("/app/config"))
        """
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub
