"""ConfigWriter: atomic JSON configuration file writer for ProjectBudgetinator.

Writes application, user, and accounts configuration files atomically using a
temp-file-then-rename pattern to prevent partial writes from corrupting config.
All file I/O routes through src.utils.centralized_file_operations.

Full implementation in M4 (config modules milestone). Canonical import form:
    from src.config.config_writer import ConfigWriter
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


class ConfigWriter:
    """Writes application and user configuration to JSON files atomically.

    Uses write-to-tmp-then-os.replace() to guarantee atomic writes.
    All file writes route through ``centralized_file_operations.py`` (§7.1).
    The ``write_accounts`` method is the sole entry point for writing account
    data; it validates that no plaintext ``password_hash`` values are written.

    Full implementation provided in M4.
    """

    def write_config(self, data: dict[str, Any], path: Path) -> None:
        """Write *data* as JSON to *path* atomically.

        Writes to ``<path>.tmp`` first, then calls ``os.replace()`` to rename
        (never writes directly to the target file).

        Args:
            data: Config dict to serialise and write.
            path: Absolute path to the target JSON file.

        Raises:
            ConfigError: If the write fails.

        Example::

            writer = ConfigWriter()
            writer.write_config({"theme": "dark"}, Path("/app/config/user.config.json"))
        """
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub

    def write_accounts(self, data: list[dict[str, Any]], path: Path) -> None:
        """Write account records to accounts.json atomically.

        This is the sole write entry point for account data (§7.1). Validates
        that no record contains a plaintext ``password_hash`` value before writing.

        Args:
            data: List of account record dicts.
            path: Absolute path to ``accounts.json``.

        Raises:
            SecurityError: If any record contains a plaintext password value.
            ConfigError: If the write fails.

        Example::

            writer = ConfigWriter()
            writer.write_accounts(accounts, Path("/app/config/accounts.json"))
        """
        raise NotImplementedError("Implemented in M4")  # noqa: EM101 — placeholder stub
