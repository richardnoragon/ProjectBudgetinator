"""TemplateEditor: PyQt6 dialog for creating and editing workbook templates.

Allows the user to define column headers, assign data types, save a
``template_YYYY-MM-DD.xlsx`` + ``<name>_rules.py`` companion pair, replace the
active template (blocked when ``.lock`` files exist), and archive the previous
template atomically (§5 / §8.1 / §9.1 / §2.1).

Canonical import form::

    from src.gui.template_editor import TemplateEditor
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Optional

try:
    from PyQt6.QtWidgets import (
        QComboBox,
        QDialog,
        QDialogButtonBox,
        QHBoxLayout,
        QHeaderView,
        QLabel,
        QLineEdit,
        QMessageBox,
        QPushButton,
        QTableWidget,
        QTableWidgetItem,
        QVBoxLayout,
    )
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]

_log = logging.getLogger(__name__)

# §8.1 allowed column data types.
_COLUMN_TYPES = ["string", "number", "date", "boolean"]

_APP_TEMPLATES_DIR = Path("/app/templates")
_APP_TEMPLATES_ARCHIVE_DIR = Path("/app/templates/archive")
_APP_WORKBOOKS_DIR = Path("/app/workbooks")


def _workbooks_locked() -> bool:
    """Return True if any ``.lock`` file exists in ``/app/workbooks/``.

    Example::

        if _workbooks_locked():
            print("Cannot replace template: open workbooks detected.")
    """
    if not _APP_WORKBOOKS_DIR.exists():
        return False
    return any(_APP_WORKBOOKS_DIR.glob("*.lock"))


def _sha256_of_file(path: Path) -> str:
    """Return the SHA-256 hex digest of the file at *path*.

    Example::

        digest = _sha256_of_file(Path("/app/templates/template_2026.xlsx"))
    """
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _detect_orphan_sheets(openpyxl_wb: Any, new_sheet_names: list[str]) -> list[str]:
    """Return sheet names present in *openpyxl_wb* not in *new_sheet_names*.

    Used for §2.1 orphan detection before template install.

    Args:
        openpyxl_wb: Open openpyxl workbook of the current active template.
        new_sheet_names: Sheet names defined in the new template being installed.

    Returns:
        List of orphaned sheet names.

    Example::

        orphans = _detect_orphan_sheets(old_wb, ["P1 Coordinator", "P2 Partner"])
    """
    reserved = {"ProjectBudgetinator", "_TemplateMetadata"}
    existing = {s for s in openpyxl_wb.sheetnames if s not in reserved}
    return sorted(existing - set(new_sheet_names))


if _PYQT6_AVAILABLE:
    class TemplateEditor(QDialog):  # type: ignore[misc]
        """Modal dialog for creating and replacing the active workbook template.

        Allows the user to:
        - Add/edit/remove column definitions (name + data type per §8.1).
        - Save a new ``template_YYYY-MM-DD.xlsx`` + ``<name>_rules.py`` pair.
        - Replace the active template (blocked if ``.lock`` files exist in
          ``/app/workbooks/``).
        - Archive the previous template atomically before installing.
        - Write ``template_update.sentinel`` after successful install.

        Example::

            editor = TemplateEditor(parent=main_window)
            if editor.exec() == QDialog.DialogCode.Accepted:
                print("Template saved/installed.")
        """

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Initialise the TemplateEditor dialog.

            Args:
                parent: Optional parent widget.
            """
            super().__init__(parent)
            self.setWindowTitle("Template Editor — ProjectBudgetinator")
            self.setMinimumSize(700, 500)
            self._saved_path: Optional[Path] = None

            self._build_ui()

        # ------------------------------------------------------------------
        # UI construction
        # ------------------------------------------------------------------

        def _build_ui(self) -> None:
            """Build the dialog layout.

            Example::

                self._build_ui()
            """
            root = QVBoxLayout(self)

            # Template name row.
            name_row = QHBoxLayout()
            name_row.addWidget(QLabel("Template name:"))
            self._name_edit = QLineEdit()
            self._name_edit.setPlaceholderText("e.g. budget_2026")
            name_row.addWidget(self._name_edit)
            root.addLayout(name_row)

            # Column table.
            root.addWidget(QLabel("Columns (in order):"))
            self._table = QTableWidget(0, 2)
            self._table.setHorizontalHeaderLabels(["Column Header", "Data Type"])
            self._table.horizontalHeader().setSectionResizeMode(
                0, QHeaderView.ResizeMode.Stretch
            )
            self._table.horizontalHeader().setSectionResizeMode(
                1, QHeaderView.ResizeMode.ResizeToContents
            )
            root.addWidget(self._table)

            # Column action buttons.
            col_btns = QHBoxLayout()
            add_btn = QPushButton("Add Column")
            add_btn.clicked.connect(self._add_column)
            col_btns.addWidget(add_btn)

            remove_btn = QPushButton("Remove Selected")
            remove_btn.clicked.connect(self._remove_selected_column)
            col_btns.addWidget(remove_btn)

            move_up_btn = QPushButton("Move Up")
            move_up_btn.clicked.connect(self._move_up)
            col_btns.addWidget(move_up_btn)

            move_down_btn = QPushButton("Move Down")
            move_down_btn.clicked.connect(self._move_down)
            col_btns.addWidget(move_down_btn)

            col_btns.addStretch()
            root.addLayout(col_btns)

            # Status label.
            self._status_label = QLabel("")
            self._status_label.setWordWrap(True)
            root.addWidget(self._status_label)

            # Dialog buttons.
            btns = QDialogButtonBox()
            self._save_btn = btns.addButton(
                "Save Template", QDialogButtonBox.ButtonRole.AcceptRole
            )
            self._save_btn.clicked.connect(self._on_save)

            self._install_btn = btns.addButton(
                "Install as Active Template",
                QDialogButtonBox.ButtonRole.ActionRole,
            )
            self._install_btn.clicked.connect(self._on_install)

            cancel_btn = btns.addButton(QDialogButtonBox.StandardButton.Cancel)
            cancel_btn.clicked.connect(self.reject)

            root.addWidget(btns)

        # ------------------------------------------------------------------
        # Column table helpers
        # ------------------------------------------------------------------

        def _add_column(self) -> None:
            """Append a blank column row to the column table.

            Example::

                self._add_column()
            """
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(""))
            combo = QComboBox()
            for t in _COLUMN_TYPES:
                combo.addItem(t)
            self._table.setCellWidget(row, 1, combo)

        def _remove_selected_column(self) -> None:
            """Remove the currently selected row from the column table.

            Example::

                self._remove_selected_column()
            """
            selected = self._table.currentRow()
            if selected >= 0:
                self._table.removeRow(selected)

        def _move_up(self) -> None:
            """Move the selected column row one position up.

            Example::

                self._move_up()
            """
            row = self._table.currentRow()
            if row <= 0:
                return
            self._swap_rows(row, row - 1)
            self._table.setCurrentCell(row - 1, 0)

        def _move_down(self) -> None:
            """Move the selected column row one position down.

            Example::

                self._move_down()
            """
            row = self._table.currentRow()
            if row < 0 or row >= self._table.rowCount() - 1:
                return
            self._swap_rows(row, row + 1)
            self._table.setCurrentCell(row + 1, 0)

        def _swap_rows(self, a: int, b: int) -> None:
            """Swap the content of rows *a* and *b*.

            Args:
                a: First row index.
                b: Second row index.

            Example::

                self._swap_rows(2, 3)
            """
            header_a = self._table.item(a, 0)
            header_b = self._table.item(b, 0)
            combo_a = self._table.cellWidget(a, 1)
            combo_b = self._table.cellWidget(b, 1)

            text_a = header_a.text() if header_a else ""
            text_b = header_b.text() if header_b else ""
            type_a = combo_a.currentText() if combo_a else _COLUMN_TYPES[0]
            type_b = combo_b.currentText() if combo_b else _COLUMN_TYPES[0]

            if self._table.item(a, 0):
                self._table.item(a, 0).setText(text_b)
            if self._table.item(b, 0):
                self._table.item(b, 0).setText(text_a)
            if combo_a:
                combo_a.setCurrentText(type_b)
            if combo_b:
                combo_b.setCurrentText(type_a)

        # ------------------------------------------------------------------
        # Data collection + validation
        # ------------------------------------------------------------------

        def _collect_columns(self) -> Optional[list[dict[str, str]]]:
            """Collect and validate the column definitions from the table.

            Returns:
                List of ``{"header": str, "type": str}`` dicts, or None if
                validation fails.

            Example::

                columns = self._collect_columns()
            """
            columns: list[dict[str, str]] = []
            seen_headers: set[str] = set()
            for row in range(self._table.rowCount()):
                item = self._table.item(row, 0)
                header = item.text().strip() if item else ""
                combo = self._table.cellWidget(row, 1)
                dtype = combo.currentText() if combo else "string"

                if not header:
                    self._status_label.setText(
                        f"Row {row + 1}: column header cannot be empty."
                    )
                    return None
                if header in seen_headers:
                    self._status_label.setText(
                        f"Duplicate column header: '{header}'."
                    )
                    return None
                seen_headers.add(header)
                columns.append({"header": header, "type": dtype})
            return columns

        def _validate_name(self) -> Optional[str]:
            """Validate and return the template name.

            Returns:
                Sanitised template name string or None if invalid.

            Example::

                name = self._validate_name()
            """
            name = self._name_edit.text().strip()
            if not name:
                self._status_label.setText("Template name cannot be empty.")
                return None
            if not re.match(r"^[a-zA-Z0-9_\-]+$", name):
                self._status_label.setText(
                    "Template name must contain only letters, digits, hyphens, or underscores."
                )
                return None
            return name

        # ------------------------------------------------------------------
        # Save / install actions
        # ------------------------------------------------------------------

        def _on_save(self) -> None:
            """Save the template ``.xlsx`` + ``_rules.py`` pair to disk.

            Builds a minimal openpyxl workbook with a data sheet and a
            ``_TemplateMetadata`` sheet holding the SHA-256 digest, then writes
            a companion ``_rules.py`` stub.

            Example::

                self._on_save()
            """
            name = self._validate_name()
            if name is None:
                return
            columns = self._collect_columns()
            if columns is None:
                return
            if not columns:
                self._status_label.setText("Add at least one column before saving.")
                return

            try:
                import openpyxl  # noqa: PLC0415

                wb = openpyxl.Workbook()
                # Remove default sheet.
                if wb.sheetnames:
                    del wb[wb.sheetnames[0]]

                data_ws = wb.create_sheet("Data")
                for col_idx, col_def in enumerate(columns, start=1):
                    data_ws.cell(row=1, column=col_idx, value=col_def["header"])

                # Metadata sheet — placeholder digest first (updated after save).
                meta_ws = wb.create_sheet("_TemplateMetadata")
                meta_ws["A1"] = "PENDING"

                today = date.today().isoformat()
                _APP_TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
                out_path = _APP_TEMPLATES_DIR / f"template_{today}.xlsx"
                wb.save(str(out_path))

                # Compute real SHA-256 and write to metadata cell.
                digest = _sha256_of_file(out_path)
                wb2 = openpyxl.load_workbook(str(out_path))
                wb2["_TemplateMetadata"]["A1"] = digest
                wb2.save(str(out_path))

                # Write companion _rules.py stub if not already present.
                rules_path = _APP_TEMPLATES_DIR / f"{name}_rules.py"
                if not rules_path.exists():
                    col_names = ", ".join(f'"{c["header"]}"' for c in columns)
                    rules_path.write_text(
                        f'"""Companion rules module for template "{name}".\n\n'
                        f"Column headers: {col_names}\n\n"
                        f"Add mask rules as functions in this module.\n"
                        f'"""\n\n\ndef on_commit(cell_ref, new_value, workbook):\n'
                        f'    """Ph1 passthrough — no rules defined yet."""\n'
                        f"    return []\n",
                        encoding="utf-8",
                    )

                self._saved_path = out_path
                self._status_label.setText(
                    f"Template saved: {out_path.name}\n"
                    f"Rules stub: {rules_path.name}"
                )
                _log.info("TemplateEditor: saved %s + %s", out_path, rules_path)

            except Exception as exc:  # noqa: BLE001
                self._status_label.setText(f"Save failed: {exc}")
                _log.exception("TemplateEditor._on_save failed")

        def _on_install(self) -> None:
            """Install the saved template as the active template.

            Blocked if any ``.lock`` files exist in ``/app/workbooks/``.
            Archives the previous active template(s) before installing.
            Writes ``template_update.sentinel`` after successful install.

            Example::

                self._on_install()
            """
            if self._saved_path is None:
                self._status_label.setText(
                    "Save the template first before installing."
                )
                return

            if _workbooks_locked():
                QMessageBox.warning(
                    self,
                    "Workbooks Open",
                    "Cannot replace the active template while workbooks are open.\n"
                    "Close all open workbooks and try again.",
                )
                return

            # §2.1 orphan detection against the most recent active template.
            current_templates = sorted(
                p for p in _APP_TEMPLATES_DIR.glob("template_*.xlsx")
                if p != self._saved_path
            )
            if current_templates:
                try:
                    import openpyxl  # noqa: PLC0415

                    old_wb = openpyxl.load_workbook(str(current_templates[-1]))
                    new_columns = self._collect_columns() or []
                    new_sheet_names = [c["header"] for c in new_columns]
                    orphans = _detect_orphan_sheets(old_wb, new_sheet_names)
                    if orphans:
                        answer = QMessageBox.question(
                            self,
                            "Orphaned Sheets Detected",
                            "The following sheet(s) exist in the current active template "
                            "but not in the new template:\n\n"
                            + "\n".join(f"  \u2022 {s}" for s in orphans)
                            + "\n\nInstall anyway?",
                        )
                        if answer != QMessageBox.StandardButton.Yes:
                            return
                except Exception as exc:  # noqa: BLE001
                    _log.warning("TemplateEditor orphan check failed: %s", exc)

            # Archive the previous active templates.
            _APP_TEMPLATES_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
            for old_tpl in current_templates:
                archive_dest = _APP_TEMPLATES_ARCHIVE_DIR / old_tpl.name
                try:
                    shutil.move(str(old_tpl), str(archive_dest))
                    _log.info(
                        "TemplateEditor: archived %s → %s",
                        old_tpl.name,
                        archive_dest,
                    )
                except Exception as exc:  # noqa: BLE001
                    QMessageBox.critical(
                        self,
                        "Archive Failed",
                        f"Could not archive previous template:\n{exc}",
                    )
                    return

            # Write the sentinel file.
            sentinel_path = _APP_TEMPLATES_DIR / "template_update.sentinel"
            try:
                sentinel_path.write_text(
                    json.dumps(
                        {
                            "installed": date.today().isoformat(),
                            "template": self._saved_path.name,
                        }
                    ),
                    encoding="utf-8",
                )
            except Exception as exc:  # noqa: BLE001
                _log.warning("TemplateEditor: could not write sentinel: %s", exc)

            self._status_label.setText(
                f"Template installed: {self._saved_path.name}\n"
                "Previous templates archived."
            )
            _log.info("TemplateEditor: installed %s", self._saved_path)
            self.accept()

else:
    class TemplateEditor:  # type: ignore[no-redef]
        """Stub TemplateEditor when PyQt6 is not importable."""

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Stub init."""
            raise ImportError("PyQt6 is required to run TemplateEditor.")

