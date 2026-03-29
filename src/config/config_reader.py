"""ConfigReader: JSON configuration file reader for ProjectBudgetinator.

Reads application, user, and accounts configuration files.
All file I/O routes through src.utils.centralized_file_operations.

Canonical import form::

    from src.config.config_reader import ConfigReader
"""

from __future__ import annotations

import copy
import logging
from pathlib import Path
from typing import Any

from config.defaults import DEFAULTS
from exceptions import ConfigError, SecurityError
from utils.centralized_file_operations import read_json_file

_log = logging.getLogger(__name__)


class ConfigReader:
    """Reads application and user configuration from JSON files.

    All file reads route through ``centralized_file_operations.py`` (§7.1).
    Raises ``ConfigError`` on missing or corrupt files; raises ``SecurityError``
    when ``accounts.json`` is absent.

    Example::

        reader = ConfigReader()
        cfg = reader.read_config(Path("/app/config/user.config.json"))
        accounts = reader.read_accounts(Path("/app/config/accounts.json"))
        user_cfg = reader.get_user_config("alice", Path("/app/config"))
    """

    def read_config(self, path: Path) -> dict[str, Any]:
        """Read a JSON config file and return its contents as a dict.

        Args:
            path: Absolute path to the JSON config file.

        Returns:
            Parsed config dict.

        Raises:
            ConfigError: If the file is missing, unreadable, or not valid JSON.

        Example::

            reader = ConfigReader()
            cfg = reader.read_config(Path("/app/config/user.config.json"))
        """
        _log.debug("ConfigReader.read_config: reading %s", path)
        try:
            result = read_json_file(path)
        except FileNotFoundError as exc:
            raise ConfigError(
                f"Config file not found: {path}",
                error_code="ERR-0500",
            ) from exc
        except ValueError as exc:
            # read_json_file raises ValueError for invalid JSON
            raise ConfigError(
                f"Config file contains invalid JSON: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc
        except OSError as exc:
            raise ConfigError(
                f"Cannot read config file: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc

        if not isinstance(result, dict):
            raise ConfigError(
                f"Config file did not contain a JSON object: {path}",
                error_code="ERR-0500",
            )
        return result

    def read_accounts(self, path: Path) -> list[dict[str, Any]]:
        """Read accounts.json and return the list of account dicts.

        This is the sole entry point for reading account data (§7.1).

        Args:
            path: Absolute path to ``accounts.json``.

        Returns:
            List of account record dicts.

        Raises:
            SecurityError: If ``accounts.json`` is missing (not ConfigError).
            ConfigError: If the file content is not valid JSON or not a list.

        Example::

            reader = ConfigReader()
            accounts = reader.read_accounts(Path("/app/config/accounts.json"))
        """
        _log.debug("ConfigReader.read_accounts: reading %s", path)
        try:
            result = read_json_file(path)
        except FileNotFoundError as exc:
            raise SecurityError(
                f"accounts.json not found: {path}",
                error_code="ERR-0600",
            ) from exc
        except ValueError as exc:
            raise ConfigError(
                f"accounts.json contains invalid JSON: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc
        except OSError as exc:
            raise ConfigError(
                f"Cannot read accounts.json: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc

        if not isinstance(result, list):
            raise ConfigError(
                f"accounts.json did not contain a JSON array: {path}",
                error_code="ERR-0500",
            )
        return result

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
        config_path = config_dir / f"user_{username}.config.json"
        _log.debug("ConfigReader.get_user_config: %s", config_path)

        if config_path.exists():
            user_cfg = self.read_config(config_path)
        else:
            _log.info(
                "ConfigReader.get_user_config: no config for %s — using defaults",
                username,
            )
            user_cfg = {}

        # Deep-merge: DEFAULTS supplies any key absent from the user file.
        merged = copy.deepcopy(DEFAULTS)
        merged.update(user_cfg)

        # Nested merge for dict-valued defaults (e.g. change_highlight).
        for key, default_value in DEFAULTS.items():
            if isinstance(default_value, dict) and isinstance(merged.get(key), dict):
                nested = copy.deepcopy(default_value)
                nested.update(merged[key])
                merged[key] = nested

        return merged
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub
