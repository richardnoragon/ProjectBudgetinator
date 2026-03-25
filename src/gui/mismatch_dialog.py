"""MismatchDialog: §2.2b structural-mismatch rejection dialog.

Shown when a workbook opened by the user does not conform to the active
template.  Presents the full mismatch report (missing sheets, unexpected
sheets, column header / order / type errors) and offers:
- **Review** — closes the dialog after the user has read the report.
- **Export JSON** — saves the mismatch report JSON to
  ``/app/logs/rejected_files_reports/`` or via file-save dialog depending
  on the ``mismatch_export_mode`` user-config key.
- **Cancel** — dismisses the dialog without action.

File is **never** opened; the rejection is absolute (§2.2b).

Canonical import form::

    from src.gui.mismatch_dialog import MismatchDialog
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from PyQt6.QtWidgets import (
        QDialog,
        QDialogButtonBox,
        QFileDialog,
        QHBoxLayout,
        QLabel,
        QMessageBox,
        QPushButton,
        QScrollArea,
        QSizePolicy,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
    from PyQt6.QtCore import Qt
    _PYQT6 = True
except ImportError:
    _PYQT6 = False  # type: ignore[assignment]

_log = logging.getLogger(__name__)

_REJECTED_FILES_DIR = Path("/app/logs/rejected_files_reports")


def _format_mismatch_text(mismatch: Any, filename: str) -> str:
    """Render the mismatch data as human-readable plain text.

    Args:
        mismatch: A ``StructuralMismatch`` instance from ``core.workbook``.
        filename: Workbook filename for context in the report header.

    Returns:
        Multi-line plain-text string suitable for display in ``QTextEdit``.

    Example::

        text = _format_mismatch_text(mismatch, "budget_2026.xlsx")
    """
    lines = [
        f"Mismatch Report — {filename}",
        "=" * 60,
        "",
    ]

    if mismatch.missing_sheets:
        lines.append("Missing sheets (present in template, absent in file):")
        for s in mismatch.missing_sheets:
            lines.append(f"  \u2022 {s}")
        lines.append("")

    if mismatch.unexpected_sheets:
        lines.append("Unexpected sheets (present in file, not in template):")
        for s in mismatch.unexpected_sheets:
            lines.append(f"  \u2022 {s}")
        lines.append("")

    if mismatch.column_errors:
        lines.append("Column / header errors:")
        for err in mismatch.column_errors:
            sheet = err.get("sheet", "?")
            etype = err.get("error", "?")
            expected = err.get("expected", "?")
            actual = err.get("actual", "?")
            col_idx = err.get("column_index", "?")
            lines.append(
                f"  \u2022 [{sheet}] column {col_idx}: {etype} "
                f"(expected={expected!r}, actual={actual!r})"
            )
        lines.append("")

    if not mismatch.has_errors():
        lines.append("(No mismatches found — this dialog should not have been shown.)")

    return "\n".join(lines)


if _PYQT6:
    class MismatchDialog(QDialog):  # type: ignore[misc]
        """Dialog showing the §2.2b structural-mismatch rejection report.

        The workbook was already rejected before this dialog is shown.
        Provides Review, Export JSON, and Cancel actions.

        Args:
            mismatch: ``StructuralMismatch`` instance from ``Workbook.open()``.
            workbook_path: Path to the rejected workbook (for display and naming).
            export_mode: ``"always_ask"`` (default) or ``"auto"`` (saves directly
                to ``/app/logs/rejected_files_reports/`` without prompt).
            parent: Optional parent widget.

        Example::

            dialog = MismatchDialog(mismatch, path, parent=main_window)
            dialog.exec()  # always rejected; dialog is informational only
        """

        def __init__(
            self,
            mismatch: Any,
            workbook_path: Path,
            export_mode: str = "always_ask",
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise the MismatchDialog.

            Args:
                mismatch: ``StructuralMismatch`` data object.
                workbook_path: Path to the rejected file.
                export_mode: ``"always_ask"`` or ``"auto"``.
                parent: Optional parent widget.
            """
            super().__init__(parent)
            self._mismatch = mismatch
            self._workbook_path = workbook_path
            self._export_mode = export_mode

            self.setWindowTitle("File Rejected — Structural Mismatch")
            self.setMinimumSize(640, 420)
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the dialog layout.

            Example::

                self._build_ui()
            """
            root = QVBoxLayout(self)

            # Header label.
            header = QLabel(
                f"<b>{self._workbook_path.name}</b> cannot be opened because it does "
                "not match the active template."
            )
            header.setWordWrap(True)
            root.addWidget(header)

            # Mismatch text area.
            report_text = _format_mismatch_text(
                self._mismatch, self._workbook_path.name
            )
            text_edit = QTextEdit()
            text_edit.setReadOnly(True)
            text_edit.setPlainText(report_text)
            text_edit.setMinimumHeight(220)
            root.addWidget(text_edit)

            # Button row.
            btn_row = QHBoxLayout()

            review_btn = QPushButton("Review")
            review_btn.clicked.connect(self.accept)
            btn_row.addWidget(review_btn)

            export_btn = QPushButton("Export JSON…")
            export_btn.clicked.connect(self._on_export)
            btn_row.addWidget(export_btn)

            cancel_btn = QPushButton("Cancel")
            cancel_btn.clicked.connect(self.reject)
            btn_row.addWidget(cancel_btn)

            btn_row.addStretch()
            root.addLayout(btn_row)

        def _on_export(self) -> None:
            """Export the mismatch report as a JSON file (§2.2b).

            Destination controlled by ``export_mode``:
            - ``"auto"``: saves directly to ``/app/logs/rejected_files_reports/``.
            - ``"always_ask"`` (default): shows a QFileDialog pre-seeded with the
              rejected-file-reports directory.

            Example::

                self._on_export()
            """
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
            default_name = f"mismatch_{self._workbook_path.stem}_{ts}.json"
            _REJECTED_FILES_DIR.mkdir(parents=True, exist_ok=True)
            default_path = str(_REJECTED_FILES_DIR / default_name)

            if self._export_mode == "auto":
                save_path = default_path
            else:
                save_path, _ = QFileDialog.getSaveFileName(
                    self,
                    "Export Mismatch Report",
                    default_path,
                    "JSON files (*.json);;All files (*)",
                )
                if not save_path:
                    return

            payload = {
                "workbook": str(self._workbook_path),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "mismatch": self._mismatch.to_dict(),
            }
            try:
                Path(save_path).write_text(
                    json.dumps(payload, indent=2), encoding="utf-8"
                )
                QMessageBox.information(
                    self,
                    "Export Complete",
                    f"Mismatch report saved to:\n{save_path}",
                )
                _log.info("MismatchDialog: exported report to %s", save_path)
            except Exception as exc:  # noqa: BLE001
                QMessageBox.critical(
                    self,
                    "Export Failed",
                    f"Could not save report:\n{exc}",
                )
                _log.exception("MismatchDialog: export failed")

else:
    class MismatchDialog:  # type: ignore[no-redef]
        """Stub MismatchDialog when PyQt6 is not importable."""

        def __init__(
            self,
            mismatch: Any,
            workbook_path: Any,
            export_mode: str = "always_ask",
            parent: Optional[Any] = None,
        ) -> None:
            """Stub init."""
            raise ImportError("PyQt6 is required to run MismatchDialog.")
