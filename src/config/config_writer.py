"""ConfigWriter: atomic JSON configuration file writer for ProjectBudgetinator.

Writes application, user, and accounts configuration files atomically using a
temp-file-then-rename pattern to prevent partial writes from corrupting config.
All file I/O routes through src.utils.centralized_file_operations.

Canonical import form::

    from src.config.config_writer import ConfigWriter
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from exceptions import ConfigError, SecurityError
from utils.centralized_file_operations import write_json_file

_log = logging.getLogger(__name__)

# Heuristic: any value that looks like a bcrypt / sha256 hash but is shorter
# than the minimum expected length is likely plaintext.  Any value starting
# with "$2" is treated as a bcrypt hash (safe).  An empty string is also safe.
_MIN_HASH_LENGTH = 32


def _is_likely_plaintext_password(value: str) -> bool:
    """Return True if *value* looks like a plaintext password rather than a hash.

    Args:
        value: The candidate ``password_hash`` string to inspect.

    Returns:
        ``True`` when the string appears to be plaintext.
    """
    if not value:
        return False  # empty is acceptable (disabled account)
    if value.startswith("$2"):  # bcrypt family
        return False
    if len(value) >= _MIN_HASH_LENGTH:
        return False
    # Short non-hash-like string — treat as plaintext.
    return True


class ConfigWriter:
    """Writes application and user configuration to JSON files atomically.

    Uses write-to-tmp-then-os.replace() to guarantee atomic writes.
    All file writes route through ``centralized_file_operations.py`` (§7.1).
    The ``write_accounts`` method is the sole entry point for writing account
    data; it validates that no plaintext ``password_hash`` values are written.

    Example::

        writer = ConfigWriter()
        writer.write_config({"theme": "dark"}, Path("/app/config/user.config.json"))
        writer.write_accounts(accounts, Path("/app/config/accounts.json"))
    """

    def write_config(self, data: dict[str, Any], path: Path) -> None:
        """Write *data* as JSON to *path* atomically.

        Writes to ``<path>.tmp`` first, then calls ``os.replace()`` to rename
        (never writes directly to the target file).

        Args:
            data: Config dict to serialise and write.
            path: Absolute path to the target JSON file.

        Raises:
            ConfigError: If the write fails for any reason.

        Example::

            writer = ConfigWriter()
            writer.write_config({"theme": "dark"}, Path("/app/config/user.config.json"))
        """
        _log.debug("ConfigWriter.write_config: writing %s", path)
        try:
            write_json_file(data, path, atomic=True)
        except (OSError, TypeError, ValueError) as exc:
            raise ConfigError(
                f"Failed to write config file: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc

    def write_accounts(self, data: list[dict[str, Any]], path: Path) -> None:
        """Write account records to accounts.json atomically.

        This is the sole write entry point for account data (§7.1). Validates
        that no record contains a plaintext ``password_hash`` value before writing.

        Args:
            data: List of account record dicts.
            path: Absolute path to ``accounts.json``.

        Raises:
            SecurityError: If any record contains a plaintext password value.
            ConfigError: If the write fails for any reason.

        Example::

            writer = ConfigWriter()
            writer.write_accounts(accounts, Path("/app/config/accounts.json"))
        """
        _log.debug("ConfigWriter.write_accounts: validating %d records", len(data))
        for i, record in enumerate(data):
            raw_hash = record.get("password_hash", "")
            if isinstance(raw_hash, str) and _is_likely_plaintext_password(raw_hash):
                raise SecurityError(
                    f"accounts record [{i}] appears to contain a plaintext "
                    f"password_hash — refusing to write.",
                    error_code="ERR-0600",
                )

        _log.debug("ConfigWriter.write_accounts: writing %s", path)
        try:
            write_json_file(data, path, atomic=True)
        except (OSError, TypeError, ValueError) as exc:
            raise ConfigError(
                f"Failed to write accounts.json: {path} — {exc}",
                error_code="ERR-0500",
            ) from exc
