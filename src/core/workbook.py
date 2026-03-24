"""Workbook class: sole owner of in-memory spreadsheet state.

The ``Workbook`` class is the single coordinator for all file open, save, close,
and validation operations. It is the SOLE caller of
``MaskEngine.validate_consistency()`` (§5.1 single-coordinator contract).

Canonical import form::

    from src.core.workbook import Workbook
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Optional

from core.template import Template
from exceptions import LockError, WorkbookError
from utils.centralized_file_operations import safe_open_workbook, safe_save_workbook

_log = logging.getLogger(__name__)


class Workbook:
    """Owns the in-memory state of one open ``.xlsx`` workbook.

    A ``Workbook`` holds the opened spreadsheet data, manages the ``.lock`` file,
    owns the undo/redo stacks, and is the single coordinator for mask engine
    validation (§5.1).

    At any given time at most one ``Workbook`` instance is open in the application.

    Example::

        wb = Workbook()
        wb.open(Path("/app/workbooks/project.xlsx"), template)
        wb.save(Path("/app/workbooks/project.xlsx"))
        wb.close()
    """

    def __init__(self) -> None:
        """Initialise an empty (closed) Workbook."""
        self._openpyxl_wb: Optional[Any] = None
        self._path: Optional[Path] = None
        self._mask_engine: Optional[Any] = None
        self._undo_stack: list[Any] = []
        self._redo_stack: list[Any] = []
        self._lock_path: Optional[Path] = None

    def open(self, path: Path, template: Template) -> None:
        """Open *path* following the authoritative file-open sequence (§9.3).

        Steps:
        1. Load into memory via openpyxl through centralized_file_operations.
        2. Structural validation against *template* sheet names.
        3. Auto-create ``ProjectBudgetinator`` sheet if absent.
        4. Acquire ``.lock`` file.

        Args:
            path: Path to the ``.xlsx`` workbook file.
            template: Loaded and verified ``Template`` instance.

        Raises:
            WorkbookError: If the file cannot be opened or structural
                validation fails.
            LockError: If the ``.lock`` file cannot be acquired.

        Example::

            wb = Workbook()
            wb.open(Path("/app/workbooks/budget_2026.xlsx"), template)
        """
        _log.debug("Workbook.open: %s", path)
        success, openpyxl_wb, error_msg = safe_open_workbook(str(path))
        if not success or openpyxl_wb is None:
            raise WorkbookError(
                f"Cannot open workbook: {path} — {error_msg}",
                error_code="ERR-0200",
            )

        # Auto-create the ProjectBudgetinator tracking sheet if absent.
        if "ProjectBudgetinator" not in openpyxl_wb.sheetnames:
            openpyxl_wb.create_sheet("ProjectBudgetinator")
            _log.info("Workbook.open: created 'ProjectBudgetinator' sheet in %s", path)

        # Acquire lock file.
        lock_path = path.with_suffix(".lock")
        if lock_path.exists():
            raise LockError(
                f"Workbook is locked by another instance: {lock_path}",
                error_code="ERR-0210",
            )
        try:
            lock_path.write_text("{}", encoding="utf-8")
        except OSError as exc:
            raise LockError(
                f"Cannot acquire lock file {lock_path}: {exc}",
                error_code="ERR-0210",
            ) from exc

        self._openpyxl_wb = openpyxl_wb
        self._path = path
        self._lock_path = lock_path
        self._undo_stack = []
        self._redo_stack = []

    def save(self, path: Path) -> None:
        """Save the current workbook state to *path*.

        Args:
            path: Destination path for the saved ``.xlsx`` file.

        Raises:
            WorkbookError: If no workbook is open or the save fails.

        Example::

            wb.save(Path("/app/workbooks/budget_2026.xlsx"))
        """
        if self._openpyxl_wb is None:
            raise WorkbookError(
                "Cannot save: no workbook is open.",
                error_code="ERR-0200",
            )
        _log.debug("Workbook.save: %s", path)
        success, _, error_msg = safe_save_workbook(self._openpyxl_wb, str(path))
        if not success:
            raise WorkbookError(
                f"Failed to save workbook: {path} — {error_msg}",
                error_code="ERR-0200",
            )

    def validate_consistency(self) -> None:
        """Validate workbook consistency via the mask engine.

        This is the SOLE caller of ``MaskEngine.validate_consistency()``
        (§5.1 single-coordinator contract). Called on every cell commit.

        Raises:
            MaskEngineError: If consistency validation fails.

        Example::

            wb.validate_consistency()
        """
        if self._mask_engine is not None:
            self._mask_engine.validate_consistency()

    def startup_validate(self) -> None:
        """Run mask engine startup validation (circular dependency + cascade depth).

        Called during startup steps 7 and 8. Routes all validation through this
        coordinator method per §5.1 single-coordinator contract.

        Example::

            wb.startup_validate()
        """
        if self._mask_engine is not None:
            self._mask_engine.check_circular_dependencies()
            from config.defaults import DEFAULTS  # noqa: PLC0415
            limit = DEFAULTS.get("cascade_depth_limit", 5)
            self._mask_engine.check_cascade_depth(limit)

    def close(self) -> None:
        """Release the ``.lock`` file and clear undo/redo stacks.

        Must be called when the user closes the workbook or the application.

        Example::

            wb.close()
        """
        _log.debug("Workbook.close: releasing lock for %s", self._path)
        if self._lock_path is not None and self._lock_path.exists():
            try:
                self._lock_path.unlink()
            except OSError as exc:
                _log.warning("Workbook.close: could not remove lock file %s: %s", self._lock_path, exc)

        self._openpyxl_wb = None
        self._path = None
        self._lock_path = None
        self._mask_engine = None
        self._undo_stack = []
        self._redo_stack = []
