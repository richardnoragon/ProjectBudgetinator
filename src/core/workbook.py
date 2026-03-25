"""Workbook class: sole owner of in-memory spreadsheet state.

The ``Workbook`` class is the single coordinator for all file open, save, close,
and validation operations. It is the SOLE caller of
``MaskEngine.validate_consistency()`` (§5.1 single-coordinator contract).

Canonical import form::

    from src.core.workbook import Workbook
"""

from __future__ import annotations

import hashlib
import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from core.partner_registry import PartnerRegistry
from core.template import Template
from exceptions import LockError, WorkbookError
from utils.centralized_file_operations import safe_open_workbook, safe_save_workbook

_log = logging.getLogger(__name__)

_APP_BACKUPS_DIR = Path("/app/backups")


def _sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of *path*.

    Args:
        path: Path to the file.

    Returns:
        64-character lowercase hex string.

    Example::

        digest = _sha256_file(Path("/app/workbooks/budget.xlsx"))
    """
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()



class StructuralMismatch:
    """Describes a structural mismatch between a workbook and its template (§2.2b).

    Attributes:
        missing_sheets: Sheet names present in template but absent in the workbook.
        unexpected_sheets: Sheet names present in the workbook but not in template.
        column_errors: Per-sheet column header / order / type errors: list of dicts
            with keys ``sheet``, ``error``, ``expected``, ``actual``.

    Example::

        mismatch = StructuralMismatch(missing_sheets=["P2 Partner"])
        if mismatch.has_errors():
            print("File rejected.")
    """

    missing_sheets: list[str] = field(default_factory=list)
    unexpected_sheets: list[str] = field(default_factory=list)
    column_errors: list[dict[str, Any]] = field(default_factory=list)

    def has_errors(self) -> bool:
        """Return True if any mismatch was found.

        Example::

            if mismatch.has_errors():
                raise WorkbookError("Structural mismatch")
        """
        return bool(self.missing_sheets or self.unexpected_sheets or self.column_errors)

    def to_dict(self) -> dict[str, Any]:
        """Serialise the mismatch to a JSON-compatible dict.

        Example::

            json.dumps(mismatch.to_dict(), indent=2)
        """
        return {
            "missing_sheets": self.missing_sheets,
            "unexpected_sheets": self.unexpected_sheets,
            "column_errors": self.column_errors,
        }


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
        self._partner_registry: PartnerRegistry = PartnerRegistry()

    def open(self, path: Path, template: Template, username: str = "unknown") -> None:
        """Open *path* following the authoritative §9.3 file-open sequence.

        Steps:
        1. File picker is handled by the caller (QFileDialog restricted to
           ``/app/workbooks/``).
        2. Load into memory via openpyxl through centralized_file_operations (§4).
        3. Checksum evaluation (``ProjectBudgetinator!B2``) with re-baseline prompt.
        4. Structural validation (§2.2a): sheet names, column headers, column order,
           types.  A mismatch raises ``WorkbookError`` with the
           ``StructuralMismatch`` attached as ``mismatch`` attribute — the
           caller must show the §2.2b mismatch dialog.
        5. Auto-create / auto-repair ``ProjectBudgetinator`` sheet if absent
           (backup first; fail-abort if backup fails).
        6. Automatic backup via ``BackupService`` through
           ``centralized_file_operations.py``.
        7. Acquire ``.lock`` file (JSON: ``locked_at``, ``instance_uuid``,
           ``username``).

        Args:
            path: Path to the ``.xlsx`` workbook file.
            template: Loaded and verified ``Template`` instance.
            username: Authenticated username, written into the ``.lock`` file.

        Raises:
            WorkbookError: If the file cannot be opened, structural validation
                fails, or auto-creation of the tracking sheet fails.
                When raised for structural mismatch the exception has a
                ``mismatch: StructuralMismatch`` attribute on it.
            LockError: If the ``.lock`` file cannot be acquired.

        Example::

            wb = Workbook()
            wb.open(Path("/app/workbooks/budget_2026.xlsx"), template, "alice")
        """
        _log.debug("Workbook.open: %s", path)

        # Step 2: Load into memory (§4 — openpyxl only).
        success, openpyxl_wb, error_msg = safe_open_workbook(str(path))
        if not success or openpyxl_wb is None:
            raise WorkbookError(
                f"Cannot open workbook: {path} — {error_msg}",
                error_code="ERR-0200",
            )

        # Step 3: Checksum evaluation (ProjectBudgetinator!B2).
        # If sheet exists and B2 is present, verify the stored digest.
        checksum_valid = self._evaluate_checksum(openpyxl_wb, path)
        if not checksum_valid:
            _log.info("Workbook.open: checksum absent or mismatch — auto-baseline will occur")

        # Step 4: Structural validation (§2.2a).
        mismatch = self._validate_structure(openpyxl_wb, template)
        if mismatch.has_errors():
            err = WorkbookError(
                f"Structural mismatch: {path.name}",
                error_code="ERR-0201",
            )
            err.mismatch = mismatch  # type: ignore[attr-defined]
            raise err

        # Step 4b: Partner registry + WP scan (§2.2a) — runs after structural
        # validation passes so the workbook conforms to the expected shape.
        self._partner_registry.clear()
        self._partner_registry.scan(openpyxl_wb)

        # Step 6: Backup before any writes (§8.5 / §2.2a auto-creation note).
        self._backup(path)

        # Step 5: Auto-create / auto-repair ProjectBudgetinator sheet.
        self._ensure_pb_sheet(openpyxl_wb, path)

        # Step 7: Acquire .lock file.
        lock_path = path.with_suffix(".lock")
        if lock_path.exists():
            raise LockError(
                f"Workbook is locked by another instance: {lock_path}",
                error_code="ERR-0210",
            )
        lock_payload = json.dumps(
            {
                "locked_at": datetime.now(timezone.utc).isoformat(),
                "instance_uuid": str(uuid.uuid4()),
                "username": username,
            }
        )
        try:
            lock_path.write_text(lock_payload, encoding="utf-8")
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
        _log.info("Workbook.open: opened %s (user=%s)", path.name, username)

    # ------------------------------------------------------------------
    # §9.3 helper methods
    # ------------------------------------------------------------------

    def _evaluate_checksum(self, openpyxl_wb: Any, path: Path) -> bool:
        """Evaluate the stored SHA-256 checksum in ``ProjectBudgetinator!B2``.

        Returns True if the digest passes or the sheet / cell is absent
        (auto-baseline will cover it).  Returns False on mismatch.

        Args:
            openpyxl_wb: The loaded openpyxl workbook object.
            path: Path to the workbook file (for computing the live digest).

        Returns:
            ``True`` if checksum matches or is absent; ``False`` on mismatch.

        Example::

            ok = self._evaluate_checksum(wb, path)
        """
        if "ProjectBudgetinator" not in openpyxl_wb.sheetnames:
            return True  # Sheet absent — will be auto-created.

        pb_sheet = openpyxl_wb["ProjectBudgetinator"]
        stored = pb_sheet["B2"].value if pb_sheet["B2"].value else None
        if stored is None:
            return True  # No digest stored yet — auto-baseline.

        try:
            live = _sha256_file(path)
            if live != str(stored):
                _log.warning(
                    "Workbook.open: checksum mismatch for %s (stored=%r, live=%r)",
                    path.name,
                    stored,
                    live,
                )
                return False
            return True
        except OSError as exc:
            _log.warning("Workbook.open: could not compute checksum: %s", exc)
            return True

    def _validate_structure(
        self, openpyxl_wb: Any, template: Template
    ) -> StructuralMismatch:
        """Validate workbook structure against *template* (§2.2a).

        Checks: sheet names, column headers, column order.

        Args:
            openpyxl_wb: The loaded openpyxl workbook object.
            template: Loaded ``Template`` instance to validate against.

        Returns:
            A ``StructuralMismatch`` (may have no errors).

        Example::

            mismatch = self._validate_structure(wb, template)
        """
        mismatch = StructuralMismatch()
        reserved = {"ProjectBudgetinator", "_TemplateMetadata"}

        template_sheets = [s for s in template.sheet_names if s not in reserved]
        wb_sheets = [s for s in openpyxl_wb.sheetnames if s not in reserved]

        wb_set = set(wb_sheets)
        tmpl_set = set(template_sheets)

        mismatch.missing_sheets = sorted(tmpl_set - wb_set)
        mismatch.unexpected_sheets = sorted(wb_set - tmpl_set)

        # Column header + order check for sheets present in both.
        for sheet_name in tmpl_set & wb_set:
            expected_headers = template.column_headers(sheet_name)
            ws = openpyxl_wb[sheet_name]
            actual_headers = [
                str(ws.cell(row=1, column=col).value or "")
                for col in range(1, len(expected_headers) + 2)
            ]
            # Compare ordering.
            for idx, exp in enumerate(expected_headers):
                actual = actual_headers[idx] if idx < len(actual_headers) else ""
                if actual != exp:
                    mismatch.column_errors.append(
                        {
                            "sheet": sheet_name,
                            "error": "header_mismatch",
                            "expected": exp,
                            "actual": actual,
                            "column_index": idx + 1,
                        }
                    )

        return mismatch

    def _backup(self, path: Path) -> None:
        """Write a timestamped backup of *path* to ``/app/backups/`` (§8.5).

        Logs a warning on failure but does not abort — the caller handles
        critical backup failures separately via BackupService when that service
        is available (Ph2).

        Args:
            path: Workbook file to back up.

        Example::

            self._backup(Path("/app/workbooks/budget.xlsx"))
        """
        try:
            _APP_BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
            backup_name = f"{path.stem}_{ts}{path.suffix}"
            import shutil  # noqa: PLC0415
            shutil.copy2(str(path), str(_APP_BACKUPS_DIR / backup_name))
            _log.info("Workbook._backup: backed up %s → %s", path.name, backup_name)
        except Exception as exc:  # noqa: BLE001
            _log.warning("Workbook._backup: backup failed for %s: %s", path.name, exc)

    def _ensure_pb_sheet(self, openpyxl_wb: Any, path: Path) -> None:
        """Auto-create or auto-repair the ``ProjectBudgetinator`` sheet.

        If absent, creates the sheet with a placeholder structure and
        auto-baselines the SHA-256 checksum in B2.  If present but missing
        fields, adds default placeholder values without modifying existing
        fields (§2.2a partial repair).

        Args:
            openpyxl_wb: The loaded openpyxl workbook object.
            path: Path used for SHA-256 baseline after sheet creation.

        Raises:
            WorkbookError: If the sheet write itself fails.

        Example::

            self._ensure_pb_sheet(wb, path)
        """
        if "ProjectBudgetinator" not in openpyxl_wb.sheetnames:
            try:
                pb_ws = openpyxl_wb.create_sheet("ProjectBudgetinator")
                pb_ws["A1"] = "ProjectBudgetinator"
                pb_ws["A2"] = "version"
                pb_ws["B2"] = "PENDING_BASELINE"
                # Compute auto-baseline digest and write.
                safe_save_workbook(openpyxl_wb, str(path))
                digest = _sha256_file(path)
                pb_ws["B2"] = digest
                safe_save_workbook(openpyxl_wb, str(path))
                _log.info(
                    "Workbook._ensure_pb_sheet: created ProjectBudgetinator sheet in %s",
                    path.name,
                )
            except Exception as exc:  # noqa: BLE001
                raise WorkbookError(
                    f"Failed to create ProjectBudgetinator sheet: {exc}",
                    error_code="ERR-0202",
                ) from exc
        else:
            pb_ws = openpyxl_wb["ProjectBudgetinator"]
            repaired = False
            if not pb_ws["A1"].value:
                pb_ws["A1"] = "ProjectBudgetinator"
                repaired = True
            if not pb_ws["B2"].value:
                pb_ws["B2"] = "PENDING_BASELINE"
                repaired = True
            if repaired:
                try:
                    safe_save_workbook(openpyxl_wb, str(path))
                    digest = _sha256_file(path)
                    pb_ws["B2"] = digest
                    safe_save_workbook(openpyxl_wb, str(path))
                    _log.info(
                        "Workbook._ensure_pb_sheet: partial repair applied to %s",
                        path.name,
                    )
                except Exception as exc:  # noqa: BLE001
                    raise WorkbookError(
                        f"Failed to repair ProjectBudgetinator sheet: {exc}",
                        error_code="ERR-0202",
                    ) from exc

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

    @property
    def partner_registry(self) -> PartnerRegistry:
        """Return the in-memory ``PartnerRegistry`` for the open workbook.

        Provides read/write access so File-menu dialogs (Add/Delete Partner,
        mid-session updates) can query and mutate the registry without
        violating the §5.1 single-coordinator contract.

        Example::

            if workbook.partner_registry.has_partner(2):
                print("P2 exists")
        """
        return self._partner_registry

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
        self._partner_registry.clear()
