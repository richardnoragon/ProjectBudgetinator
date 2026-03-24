"""BackupService: versioned backup management for ProjectBudgetinator.

Creates, lists, and restores versioned backups of ``.xlsx`` workbook files.
All file I/O routes through ``src.utils.centralized_file_operations``.

Full implementation in M7 (services milestone). Canonical import form:
    from src.services.backup_service import BackupService
"""

from __future__ import annotations

from pathlib import Path


class BackupService:
    """Creates and manages versioned backups of workbook files.

    All file operations route through ``centralized_file_operations.py`` (§7.1).
    Backup filenames include an ISO 8601 timestamp to guarantee uniqueness.

    Full implementation in M7.

    Example::

        svc = BackupService()
        backup_path = svc.create_backup(
            Path("/app/workbooks/budget.xlsx"),
            Path("/app/backups/"),
        )
    """

    def create_backup(self, source: Path, backup_dir: Path) -> Path:
        """Create a timestamped backup of *source* in *backup_dir*.

        Args:
            source: Path to the ``.xlsx`` file to back up.
            backup_dir: Directory in which the backup will be created.

        Returns:
            Path to the newly created backup file.

        Raises:
            BackupError: If the backup cannot be created.

        Example::

            svc = BackupService()
            backup = svc.create_backup(
                Path("/app/workbooks/budget.xlsx"),
                Path("/app/backups/"),
            )
        """
        raise NotImplementedError("Implemented in M7")  # noqa: EM101 — placeholder stub
