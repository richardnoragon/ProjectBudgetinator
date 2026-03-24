"""Workbook class: sole owner of in-memory spreadsheet state.

The ``Workbook`` class is the single coordinator for all file open, save, close,
and validation operations. It is the SOLE caller of
``MaskEngine.validate_consistency()`` (§5.1 single-coordinator contract).

Full implementation in M5 (core modules milestone). Canonical import form:
    from src.core.workbook import Workbook
"""

from __future__ import annotations

from pathlib import Path

from src.core.template import Template


class Workbook:
    """Owns the in-memory state of one open ``.xlsx`` workbook.

    A ``Workbook`` holds the opened spreadsheet data, manages the ``.lock`` file,
    owns the undo/redo stacks, and is the single coordinator for mask engine
    validation (§5.1).

    At any given time at most one ``Workbook`` instance is open in the application.

    Full implementation in M5.

    Example::

        wb = Workbook()
        wb.open(Path("/app/workbooks/project.xlsx"), template)
        wb.save(Path("/app/workbooks/project.xlsx"))
        wb.close()
    """

    def open(self, path: Path, template: Template) -> None:
        """Open *path* following the authoritative file-open sequence (§9.3).

        Steps:
        1. File picker restricted to ``/app/workbooks/`` (QFileDialog).
        2. Load into memory via openpyxl (not pandas — §4).
        3. Checksum evaluation with re-baseline prompt.
        4. Structural validation (§2.2a).
        5. Auto-create ``ProjectBudgetinator`` sheet if absent.
        6. Automatic backup via ``BackupService``.
        7. Acquire ``.lock`` file (JSON: ``locked_at``, ``instance_uuid``, ``username``).

        Args:
            path: Path to the ``.xlsx`` workbook file.
            template: Loaded and verified ``Template`` instance.

        Raises:
            WorkbookError: If the file cannot be opened.
            LockError: If the ``.lock`` file cannot be acquired.

        Example::

            wb = Workbook()
            wb.open(Path("/app/workbooks/budget_2026.xlsx"), template)
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def save(self, path: Path) -> None:
        """Save the current workbook state to *path*.

        Args:
            path: Destination path for the saved ``.xlsx`` file.

        Raises:
            WorkbookError: If the save fails.

        Example::

            wb.save(Path("/app/workbooks/budget_2026.xlsx"))
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def validate_consistency(self) -> None:
        """Validate workbook consistency via the mask engine.

        This is the SOLE caller of ``MaskEngine.validate_consistency()``
        (§5.1 single-coordinator contract). Called on every cell commit.

        Raises:
            MaskEngineError: If consistency validation fails.

        Example::

            wb.validate_consistency()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def startup_validate(self) -> None:
        """Run mask engine startup validation (circular dependency + cascade depth).

        Called during startup steps 7 and 8. Routes all validation through this
        coordinator method per §5.1 single-coordinator contract.

        Example::

            wb.startup_validate()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def close(self) -> None:
        """Release the ``.lock`` file and clear undo/redo stacks.

        Must be called when the user closes the workbook or the application.

        Example::

            wb.close()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub
