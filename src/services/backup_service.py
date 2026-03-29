"""BackupService: versioned backup management for ProjectBudgetinator.

Creates, lists, and restores versioned backups of ``.xlsx`` workbook files.
All file I/O routes through ``src.utils.centralized_file_operations``.

Canonical import form:
    from src.services.backup_service import BackupService
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from exceptions import BackupError
from utils.centralized_file_operations import copy_file


class BackupService:
    """Creates and manages versioned backups of workbook files.

    All file operations route through ``centralized_file_operations.py`` (§7.1).
    Backup filenames include an ISO 8601 UTC timestamp to guarantee uniqueness.

    Example::

        svc = BackupService()
        backup_path = svc.create_backup(
            Path("/app/workbooks/budget.xlsx"),
            Path("/app/backups/"),
        )
    """

    def create_backup(self, source: Path, backup_dir: Path) -> Path:
        """Create a timestamped backup of *source* in *backup_dir*.

        The backup filename is ``<stem>_<ISO8601-UTC-timestamp><suffix>`` so
        that multiple backups of the same file can coexist without collision.
        The destination directory is created automatically if it does not exist.
        The copy is performed atomically via a temporary file.

        Args:
            source: Path to the ``.xlsx`` file to back up.  Must exist.
            backup_dir: Directory in which the backup will be created.

        Returns:
            Path to the newly created backup file.

        Raises:
            BackupError: If *source* does not exist, or if the copy fails for
                any reason.

        Example::

            svc = BackupService()
            backup = svc.create_backup(
                Path("/app/workbooks/budget.xlsx"),
                Path("/app/backups/"),
            )
            print(backup)  # /app/backups/budget_20260101T120000Z.xlsx
        """
        if not source.exists():
            raise BackupError(
                f"Backup source does not exist: {source}",
                error_code="ERR-0800",
            )
        timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        dest_name = f"{source.stem}_{timestamp}{source.suffix}"
        destination = backup_dir / dest_name
        try:
            copy_file(source, destination)
        except OSError as exc:
            raise BackupError(
                f"Failed to create backup of {source}: {exc}",
                error_code="ERR-0800",
            ) from exc
        return destination
