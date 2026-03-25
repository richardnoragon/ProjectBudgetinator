"""File menu dialog flows: §9.3 canonical dialog implementations.

Implements all File menu and Modify sub-menu dialogs defined in §9.3 of the
Constitution.  Each dialog is a ``QDialog`` subclass.

Dialogs in this module:
- ``BackupDialog`` — manual versioned backup.
- ``CloneDialog`` — copy a workbook to a new location.
- ``CompareDialog`` — compare 2–3 workbooks against the active template.
- ``CreateFromTemplateDialog`` — new workbook from installed template or existing file.
- ``CreateFromScratchDialog`` — bare ``.xlsx`` with explicit user warning.
- ``AddPartnerDialog`` — add a new partner sheet (P-number + acronym).
- ``EditPartnerDialog`` — edit existing partner fields.
- ``DeletePartnerDialog`` — delete a partner sheet (P1 is blocked).
- ``AddWorkPackageDialog`` — change WP count upward (and downward with warning).
- ``DeleteWorkPackageDialog`` — delete specific WP columns.
- ``EditWorkPackageDialog`` — edit values in partner/WP intersections.
- ``RestoreDialog`` — restore workbook from a backup (newest-first list).

All dialogs respect the file-I/O rule: all write operations must go through
``src/utils/centralized_file_operations.py``.

Canonical import form::

    from src.gui.file_dialogs import BackupDialog, RestoreDialog
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import (
        QButtonGroup,
        QDialog,
        QDialogButtonBox,
        QFileDialog,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QListWidget,
        QListWidgetItem,
        QMessageBox,
        QPushButton,
        QRadioButton,
        QSizePolicy,
        QSpinBox,
        QTableWidget,
        QTableWidgetItem,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
    _PYQT6 = True
except ImportError:
    _PYQT6 = False  # type: ignore[assignment]

_log = logging.getLogger(__name__)

_APP_WORKBOOKS_DIR = Path("/app/workbooks")
_APP_TEMPLATES_DIR = Path("/app/templates")
_APP_BACKUPS_DIR = Path("/app/backups")
_APP_COMPARISONS_DIR = Path("/app/logs/comparisons")


if _PYQT6:

    # ------------------------------------------------------------------
    # BackupDialog
    # ------------------------------------------------------------------

    class BackupDialog(QDialog):  # type: ignore[misc]
        """Manual versioned backup dialog (§9.3 Backup).

        Displays the proposed backup filename and destination, allows the user
        to edit the filename, then writes the backup on confirm.

        Args:
            workbook_path: Path to the currently open workbook.
            parent: Optional parent widget.

        Example::

            dialog = BackupDialog(Path("/app/workbooks/budget.xlsx"), parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            workbook_path: Path,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise BackupDialog."""
            super().__init__(parent)
            self._workbook_path = workbook_path
            self.setWindowTitle("Backup Workbook")
            self.setMinimumWidth(480)
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the dialog UI."""
            root = QVBoxLayout(self)

            ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            default_name = f"{self._workbook_path.stem}_backup_{ts}.xlsx"

            root.addWidget(QLabel(f"Source: <b>{self._workbook_path.name}</b>"))
            root.addWidget(QLabel(f"Destination: {_APP_BACKUPS_DIR}"))

            root.addWidget(QLabel("Backup filename:"))
            self._name_edit = QLineEdit(default_name)
            root.addWidget(self._name_edit)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_confirm)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_confirm(self) -> None:
            """Execute backup on user confirmation."""
            filename = self._name_edit.text().strip()
            if not filename:
                QMessageBox.warning(self, "Backup", "Filename cannot be empty.")
                return
            _log.warning(
                "BackupDialog: full backup write deferred to M10 service layer "
                "(BackupService integration). Filename: %s",
                filename,
            )
            QMessageBox.information(
                self,
                "Backup",
                f"Backup scheduled as:\n{_APP_BACKUPS_DIR / filename}\n\n"
                "(BackupService integration deferred to M10 service layer.)",
            )
            self.accept()

    # ------------------------------------------------------------------
    # CloneDialog
    # ------------------------------------------------------------------

    class CloneDialog(QDialog):  # type: ignore[misc]
        """Clone a workbook to a new location (§9.3 Clone).

        Step 1: source file picker.
        Step 2: destination directory + filename entry.

        Args:
            parent: Optional parent widget.

        Example::

            dialog = CloneDialog(parent=win)
            dialog.exec()
        """

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Initialise CloneDialog."""
            super().__init__(parent)
            self.setWindowTitle("Clone Workbook")
            self.setMinimumWidth(520)
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the two-step clone dialog UI."""
            root = QVBoxLayout(self)

            root.addWidget(QLabel("Source workbook:"))
            src_row = QHBoxLayout()
            self._src_edit = QLineEdit()
            self._src_edit.setReadOnly(True)
            src_row.addWidget(self._src_edit)
            browse_src_btn = QPushButton("Browse…")
            browse_src_btn.clicked.connect(self._browse_source)
            src_row.addWidget(browse_src_btn)
            root.addLayout(src_row)

            root.addWidget(QLabel("Destination directory (restricted to /app/workbooks/):"))
            dst_row = QHBoxLayout()
            self._dst_edit = QLineEdit(str(_APP_WORKBOOKS_DIR))
            dst_row.addWidget(self._dst_edit)
            root.addLayout(dst_row)

            root.addWidget(QLabel("Filename:"))
            self._filename_edit = QLineEdit()
            root.addWidget(self._filename_edit)

            root.addWidget(QLabel("Extension: .xlsx (locked)"))
            root.addWidget(QLabel("Project name (optional):"))
            self._project_name_edit = QLineEdit()
            root.addWidget(self._project_name_edit)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_confirm)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _browse_source(self) -> None:
            """Open file picker for source workbook (restricted to /app/workbooks/)."""
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Select Source Workbook",
                str(_APP_WORKBOOKS_DIR),
                "Excel files (*.xlsx)",
            )
            if path:
                self._src_edit.setText(path)
                src = Path(path)
                self._filename_edit.setText(f"{src.stem}_clone")

        def _on_confirm(self) -> None:
            """Execute clone on user confirmation."""
            src = self._src_edit.text().strip()
            filename = self._filename_edit.text().strip()

            if not src:
                QMessageBox.warning(self, "Clone", "Please select a source workbook.")
                return
            if not filename:
                QMessageBox.warning(self, "Clone", "Filename cannot be empty.")
                return

            _log.warning(
                "CloneDialog: full clone write deferred to M10 service layer. "
                "src=%s, dst=%s",
                src,
                filename,
            )
            QMessageBox.information(
                self,
                "Clone",
                f"Clone scheduled:\n{src}\n→ {_APP_WORKBOOKS_DIR / (filename + '.xlsx')}\n\n"
                "(File write deferred to M10 service layer.)",
            )
            self.accept()

    # ------------------------------------------------------------------
    # CompareDialog
    # ------------------------------------------------------------------

    class CompareDialog(QDialog):  # type: ignore[misc]
        """Compare 2–3 workbooks against the active template (§9.3 Compare).

        Supports sequential file selection (mode B as described in §9.3).
        Lexicographic reference assignment is applied; user may change reference
        via radio buttons.

        Args:
            parent: Optional parent widget.

        Example::

            dialog = CompareDialog(parent=win)
            dialog.exec()
        """

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Initialise CompareDialog."""
            super().__init__(parent)
            self.setWindowTitle("Compare Workbooks")
            self.setMinimumWidth(560)
            self._files: list[str] = []
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the sequential file selection UI."""
            root = QVBoxLayout(self)

            root.addWidget(
                QLabel(
                    "Select between 2 and 3 workbooks to compare.\n"
                    "Note: reference ordering is assigned lexicographically (§9.3)."
                )
            )

            self._file_list = QListWidget()
            root.addWidget(self._file_list)

            file_btns = QHBoxLayout()
            add_btn = QPushButton("Add file…")
            add_btn.clicked.connect(self._add_file)
            file_btns.addWidget(add_btn)

            self._remove_btn = QPushButton("Remove selected")
            self._remove_btn.setEnabled(False)
            self._remove_btn.clicked.connect(self._remove_file)
            file_btns.addWidget(self._remove_btn)
            root.addLayout(file_btns)

            root.addWidget(QLabel("Reference file:"))
            self._ref_radio_group = QButtonGroup(self)
            self._ref_container = QVBoxLayout()
            root.addLayout(self._ref_container)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            self._ok_btn = btns.button(QDialogButtonBox.StandardButton.Ok)
            self._ok_btn.setEnabled(False)
            btns.accepted.connect(self._on_compare)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _add_file(self) -> None:
            """Add a file to the comparison list (max 3)."""
            if len(self._files) >= 3:
                QMessageBox.information(
                    self, "Compare", "Maximum of 3 files can be compared."
                )
                return
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Select Workbook",
                str(_APP_WORKBOOKS_DIR),
                "Excel files (*.xlsx)",
            )
            if path and path not in self._files:
                self._files.append(path)
                self._files.sort()
                self._refresh_file_list()

        def _remove_file(self) -> None:
            """Remove the currently selected file from the list."""
            row = self._file_list.currentRow()
            if row >= 0:
                del self._files[row]
                self._refresh_file_list()

        def _refresh_file_list(self) -> None:
            """Repopulate the file list widget and radio buttons."""
            self._file_list.clear()
            # Clear radio buttons.
            for btn in self._ref_radio_group.buttons():
                self._ref_radio_group.removeButton(btn)
                btn.deleteLater()
            # Clear old container items.
            while self._ref_container.count():
                item = self._ref_container.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

            for i, fpath in enumerate(self._files):
                self._file_list.addItem(Path(fpath).name)
                rb = QRadioButton(Path(fpath).name)
                if i == 0:
                    rb.setChecked(True)
                self._ref_radio_group.addButton(rb, i)
                self._ref_container.addWidget(rb)

            self._remove_btn.setEnabled(len(self._files) > 0)
            self._ok_btn.setEnabled(len(self._files) >= 2)

        def _on_compare(self) -> None:
            """Execute comparison on user confirmation."""
            if len(self._files) < 2:
                QMessageBox.warning(self, "Compare", "Please select at least 2 files.")
                return

            ref_id = self._ref_radio_group.checkedId()
            ref_file = self._files[ref_id] if ref_id >= 0 else self._files[0]

            _log.warning(
                "CompareDialog: full comparison logic deferred to M10 service layer. "
                "Files: %s, ref: %s",
                self._files,
                ref_file,
            )

            ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M")
            out_path = _APP_COMPARISONS_DIR / f"comparison_{ts}.json"
            QMessageBox.information(
                self,
                "Compare",
                f"Comparison scheduled.\nOutput: {out_path}\n\n"
                "(Comparison logic deferred to M10 service layer.)",
            )
            self.accept()

    # ------------------------------------------------------------------
    # CreateFromTemplateDialog
    # ------------------------------------------------------------------

    class CreateFromTemplateDialog(QDialog):  # type: ignore[misc]
        """Create a new workbook from an installed template (§9.3 Create from Template).

        Args:
            parent: Optional parent widget.

        Example::

            dialog = CreateFromTemplateDialog(parent=win)
            dialog.exec()
        """

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Initialise CreateFromTemplateDialog."""
            super().__init__(parent)
            self.setWindowTitle("Create from Template")
            self.setMinimumWidth(480)
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the create-from-template dialog UI."""
            root = QVBoxLayout(self)

            root.addWidget(QLabel("Destination directory:"))
            dst_row = QHBoxLayout()
            self._dst_edit = QLineEdit(str(_APP_WORKBOOKS_DIR))
            dst_row.addWidget(self._dst_edit)
            browse_dst_btn = QPushButton("Browse…")
            browse_dst_btn.clicked.connect(self._browse_dst)
            dst_row.addWidget(browse_dst_btn)
            root.addLayout(dst_row)

            root.addWidget(
                QLabel(
                    "Select template or existing validated workbook\n"
                    "(from /app/templates/ or /app/workbooks/):"
                )
            )
            src_row = QHBoxLayout()
            self._src_edit = QLineEdit()
            self._src_edit.setReadOnly(True)
            src_row.addWidget(self._src_edit)
            browse_src_btn = QPushButton("Browse…")
            browse_src_btn.clicked.connect(self._browse_source)
            src_row.addWidget(browse_src_btn)
            root.addLayout(src_row)

            root.addWidget(QLabel("New filename:"))
            self._filename_edit = QLineEdit()
            root.addWidget(self._filename_edit)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_confirm)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _browse_dst(self) -> None:
            """Browse for destination directory."""
            directory = QFileDialog.getExistingDirectory(
                self, "Select Destination", str(_APP_WORKBOOKS_DIR)
            )
            if directory:
                self._dst_edit.setText(directory)

        def _browse_source(self) -> None:
            """Browse for template or existing workbook (multi-location picker)."""
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Select Template or Workbook",
                str(_APP_TEMPLATES_DIR),
                "Excel files (*.xlsx)",
            )
            if path:
                self._src_edit.setText(path)

        def _on_confirm(self) -> None:
            """Create new workbook on confirmation."""
            src = self._src_edit.text().strip()
            filename = self._filename_edit.text().strip()
            dst = self._dst_edit.text().strip()

            if not src:
                QMessageBox.warning(self, "Create", "Please select a template or source file.")
                return
            if not filename:
                QMessageBox.warning(self, "Create", "Filename cannot be empty.")
                return

            _log.warning(
                "CreateFromTemplateDialog: file creation deferred to M10 service layer. "
                "src=%s dst=%s/%s.xlsx",
                src,
                dst,
                filename,
            )
            QMessageBox.information(
                self,
                "Create from Template",
                f"Workbook creation scheduled:\n{dst}/{filename}.xlsx\n\n"
                "(File write deferred to M10 service layer.)",
            )
            self.accept()

    # ------------------------------------------------------------------
    # CreateFromScratchDialog
    # ------------------------------------------------------------------

    class CreateFromScratchDialog(QDialog):  # type: ignore[misc]
        """Create a bare .xlsx workbook with explicit user warning (§9.3 Create from Scratch).

        The modal warning is shown before any file-picker to satisfy the §9.3
        requirement.

        Args:
            parent: Optional parent widget.

        Example::

            dialog = CreateFromScratchDialog(parent=win)
            dialog.exec()
        """

        def __init__(self, parent: Optional[Any] = None) -> None:
            """Initialise CreateFromScratchDialog with the mandatory §9.3 warning."""
            super().__init__(parent)
            self.setWindowTitle("Create from Scratch — Warning")
            self.setMinimumWidth(480)
            self._acknowledged = False
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the warning + file details UI."""
            root = QVBoxLayout(self)

            warning = QLabel(
                "<b>Warning:</b> Files created from scratch cannot be re-opened via "
                "File → Open.  They are for export or external use only."
            )
            warning.setWordWrap(True)
            warning.setStyleSheet("color: #b55400; background: #fff3cd; padding: 8px;")
            root.addWidget(warning)

            root.addWidget(QLabel("Destination directory:"))
            dst_row = QHBoxLayout()
            self._dst_edit = QLineEdit()
            dst_row.addWidget(self._dst_edit)
            browse_btn = QPushButton("Browse…")
            browse_btn.clicked.connect(self._browse_dst)
            dst_row.addWidget(browse_btn)
            root.addLayout(dst_row)

            root.addWidget(QLabel("Filename:"))
            self._filename_edit = QLineEdit()
            root.addWidget(self._filename_edit)

            root.addWidget(QLabel("Extension: .xlsx (locked)"))

            btns = QDialogButtonBox()
            confirm_btn = btns.addButton(
                "I Understand — Create", QDialogButtonBox.ButtonRole.AcceptRole
            )
            confirm_btn.clicked.connect(self._on_confirm)
            back_btn = btns.addButton("Back", QDialogButtonBox.ButtonRole.RejectRole)
            back_btn.clicked.connect(self.reject)
            cancel_btn = btns.addButton("Cancel", QDialogButtonBox.ButtonRole.DestructiveRole)
            cancel_btn.clicked.connect(self.reject)
            root.addWidget(btns)

        def _browse_dst(self) -> None:
            """Browse for destination directory."""
            directory = QFileDialog.getExistingDirectory(
                self, "Select Destination", str(_APP_WORKBOOKS_DIR)
            )
            if directory:
                self._dst_edit.setText(directory)

        def _on_confirm(self) -> None:
            """Create bare xlsx on confirmation."""
            dst = self._dst_edit.text().strip()
            filename = self._filename_edit.text().strip()

            if not dst:
                QMessageBox.warning(self, "Create from Scratch", "Please select a destination directory.")
                return
            if not filename:
                QMessageBox.warning(self, "Create from Scratch", "Filename cannot be empty.")
                return

            _log.warning(
                "CreateFromScratchDialog: file creation deferred to M10 service layer. "
                "dst=%s/%s.xlsx",
                dst,
                filename,
            )
            QMessageBox.information(
                self,
                "Create from Scratch",
                f"File creation scheduled:\n{dst}/{filename}.xlsx\n\n"
                "(File write deferred to M10 service layer.)",
            )
            self.accept()

    # ------------------------------------------------------------------
    # AddPartnerDialog
    # ------------------------------------------------------------------

    class AddPartnerDialog(QDialog):  # type: ignore[misc]
        """Add a new partner sheet (§9.3 Add Partner).

        Validates format, detects collisions via the registry, shows the
        collision dialog if needed.

        Args:
            partner_registry: The current ``PartnerRegistry`` instance.
            parent: Optional parent widget.

        Example::

            dialog = AddPartnerDialog(workbook.partner_registry, parent=win)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                print(dialog.partner_number, dialog.partner_acronym)
        """

        def __init__(
            self,
            partner_registry: Any,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise AddPartnerDialog."""
            super().__init__(parent)
            self._registry = partner_registry
            self.partner_number: Optional[int] = None
            self.partner_acronym: Optional[str] = None
            self.setWindowTitle("Add Partner")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the single-field Add Partner UI."""
            root = QVBoxLayout(self)

            root.addWidget(
                QLabel(
                    'Enter partner in the format <b>P&lt;number&gt; &lt;acronym&gt;</b> '
                    '(e.g., "P2 ACME"):'
                )
            )
            self._entry_edit = QLineEdit()
            self._entry_edit.setPlaceholderText("P2 ACME")
            root.addWidget(self._entry_edit)

            self._error_label = QLabel("")
            self._error_label.setStyleSheet("color: red;")
            root.addWidget(self._error_label)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_commit(self) -> None:
            """Validate input and check for collisions before accepting."""
            raw = self._entry_edit.text().strip()
            import re  # noqa: PLC0415
            match = re.match(r"^P(\d+)\s+(\S+)$", raw, re.IGNORECASE)
            if not match:
                self._error_label.setText(
                    "Invalid format. Use P<number> <acronym> (e.g., P2 ACME)."
                )
                return

            number = int(match.group(1))
            acronym = match.group(2).upper()

            # Collision detection on numeric partner number alone.
            if self._registry is not None and self._registry.has_partner(number):
                result = QMessageBox.question(
                    self,
                    "Partner Already Exists",
                    f"Partner P{number} already exists.\n\n"
                    "Choose:\n• Yes → Edit/Review this partner\n• No → Add a different partner",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if result == QMessageBox.StandardButton.Yes:
                    _log.info(
                        "AddPartnerDialog: user chose to review existing P%s", number
                    )
                    self.reject()
                    return
                # Allow user to correct the entry.
                self._entry_edit.clear()
                return

            self.partner_number = number
            self.partner_acronym = acronym
            _log.warning(
                "AddPartnerDialog: partner sheet creation deferred to M10 service layer. "
                "P%s %s",
                number,
                acronym,
            )
            self.accept()

    # ------------------------------------------------------------------
    # EditPartnerDialog
    # ------------------------------------------------------------------

    class EditPartnerDialog(QDialog):  # type: ignore[misc]
        """Edit an existing partner's fields (§9.3 Edit Partner).

        Numeric identifier is immutable; only other fields may be edited.

        Args:
            partner_registry: The current ``PartnerRegistry`` instance.
            parent: Optional parent widget.

        Example::

            dialog = EditPartnerDialog(workbook.partner_registry, parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            partner_registry: Any,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise EditPartnerDialog."""
            super().__init__(parent)
            self._registry = partner_registry
            self.setWindowTitle("Edit Partner")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the partner lookup + editing UI."""
            root = QVBoxLayout(self)

            root.addWidget(QLabel('Enter partner number and acronym (e.g., "P2 ACME"):'))
            self._lookup_edit = QLineEdit()
            self._lookup_edit.setPlaceholderText("P2 ACME")
            self._lookup_edit.textChanged.connect(self._on_lookup_changed)
            root.addWidget(self._lookup_edit)

            self._status_label = QLabel("")
            root.addWidget(self._status_label)

            self._fields_widget = QWidget()
            self._fields_layout = QVBoxLayout(self._fields_widget)
            self._fields_widget.setVisible(False)
            root.addWidget(self._fields_widget)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_lookup_changed(self, text: str) -> None:
            """Validate the lookup field and update UI state."""
            import re  # noqa: PLC0415
            match = re.match(r"^P(\d+)\s+(\S+)$", text.strip(), re.IGNORECASE)
            if not match:
                self._status_label.setText("")
                self._status_label.setStyleSheet("color: black;")
                self._fields_widget.setVisible(False)
                return

            number = int(match.group(1))
            if self._registry is not None and not self._registry.has_partner(number):
                self._lookup_edit.setStyleSheet("background: #ffcccc;")
                self._status_label.setText("No matching Partner found.")
                self._status_label.setStyleSheet("color: red;")
                self._fields_widget.setVisible(False)
            else:
                self._lookup_edit.setStyleSheet("")
                self._status_label.setText(f"P{number} found.")
                self._status_label.setStyleSheet("color: green;")
                self._fields_widget.setVisible(True)

        def _on_commit(self) -> None:
            """Commit edits."""
            _log.warning(
                "EditPartnerDialog: partner field update deferred to M10 service layer."
            )
            self.accept()

    # ------------------------------------------------------------------
    # DeletePartnerDialog
    # ------------------------------------------------------------------

    class DeletePartnerDialog(QDialog):  # type: ignore[misc]
        """Delete a partner sheet (§9.3 Delete Partner).  P1 is blocked.

        Args:
            partner_registry: The current ``PartnerRegistry`` instance.
            parent: Optional parent widget.

        Example::

            dialog = DeletePartnerDialog(workbook.partner_registry, parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            partner_registry: Any,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise DeletePartnerDialog."""
            super().__init__(parent)
            self._registry = partner_registry
            self.setWindowTitle("Delete Partner")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the deletion confirmation UI."""
            root = QVBoxLayout(self)

            root.addWidget(QLabel('Enter partner number and acronym (e.g., "P2 ACME"):'))
            self._entry_edit = QLineEdit()
            self._entry_edit.setPlaceholderText("P2 ACME")
            root.addWidget(self._entry_edit)

            self._status_label = QLabel("")
            root.addWidget(self._status_label)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_commit(self) -> None:
            """Validate and confirm deletion."""
            import re  # noqa: PLC0415
            raw = self._entry_edit.text().strip()
            match = re.match(r"^P(\d+)\s+(\S+)$", raw, re.IGNORECASE)
            if not match:
                self._status_label.setText("Invalid format. Use P<number> <acronym>.")
                self._status_label.setStyleSheet("color: red;")
                return

            number = int(match.group(1))

            # P1 is undeletable.
            if number == 1:
                QMessageBox.warning(
                    self,
                    "Cannot Delete P1",
                    "P1 (Coordinator) cannot be deleted.",
                )
                return

            if self._registry is not None and not self._registry.has_partner(number):
                self._entry_edit.setStyleSheet("background: #ffcccc;")
                self._status_label.setText("No matching Partner found.")
                self._status_label.setStyleSheet("color: red;")
                return

            confirm = QMessageBox.question(
                self,
                "Confirm Delete",
                f"Delete partner P{number}?\nAll related formulas will be updated.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if confirm == QMessageBox.StandardButton.Yes:
                _log.warning(
                    "DeletePartnerDialog: partner sheet deletion deferred to M10 "
                    "service layer. P%s",
                    number,
                )
                self.accept()

    # ------------------------------------------------------------------
    # AddWorkPackageDialog
    # ------------------------------------------------------------------

    class AddWorkPackageDialog(QDialog):  # type: ignore[misc]
        """Change the WP count (§9.3 Add Work Package).

        Shows the current WP count; the user enters a new "Change to" target.
        Hard-blocks count ≤ 0.  Transitions to a confirmable warning dialog
        when count is being reduced.

        Args:
            current_wp_count: Current number of work packages.
            partner_names: List of partner sheet names for the confirmation table.
            parent: Optional parent widget.

        Example::

            dialog = AddWorkPackageDialog(3, ["P1 Coordinator", "P2 ACME"], parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            current_wp_count: int,
            partner_names: list[str],
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise AddWorkPackageDialog."""
            super().__init__(parent)
            self._current_count = current_wp_count
            self._partner_names = partner_names
            self.target_count: Optional[int] = None
            self.setWindowTitle("Add Work Package")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the WP count change UI."""
            root = QVBoxLayout(self)

            root.addWidget(
                QLabel(f"Current work package count: <b>{self._current_count}</b>")
            )
            root.addWidget(QLabel("Change to:"))
            self._count_spin = QSpinBox()
            self._count_spin.setMinimum(1)
            self._count_spin.setMaximum(999)
            self._count_spin.setValue(self._current_count + 1)
            root.addWidget(self._count_spin)

            self._error_label = QLabel("")
            self._error_label.setStyleSheet("color: red;")
            root.addWidget(self._error_label)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_commit(self) -> None:
            """Validate target count and confirm."""
            count = self._count_spin.value()

            # Hard-block ≤ 0 (enforced at step 2 before any other logic).
            if count <= 0:
                self._error_label.setText("Work package count must be at least 1.")
                return

            # Reducing WP count requires a confirmable warning.
            if count < self._current_count:
                wps_removed = self._current_count - count
                warn_result = QMessageBox.warning(
                    self,
                    "Reducing Work Package Count",
                    f"This will remove {wps_removed} work package(s) from all partners.\n"
                    "Non-zero values will be lost.\n\nProceed?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if warn_result != QMessageBox.StandardButton.Yes:
                    return

            self.target_count = count
            _log.warning(
                "AddWorkPackageDialog: WP column change deferred to M10 service layer. "
                "target=%s",
                count,
            )
            self.accept()

    # ------------------------------------------------------------------
    # DeleteWorkPackageDialog
    # ------------------------------------------------------------------

    class DeleteWorkPackageDialog(QDialog):  # type: ignore[misc]
        """Delete specific WP columns (§9.3 Delete Work Package).

        Args:
            current_wp_count: Current number of work packages.
            parent: Optional parent widget.

        Example::

            dialog = DeleteWorkPackageDialog(5, parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            current_wp_count: int,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise DeleteWorkPackageDialog."""
            super().__init__(parent)
            self._current_count = current_wp_count
            self.setWindowTitle("Delete Work Package")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the WP deletion UI."""
            root = QVBoxLayout(self)

            root.addWidget(
                QLabel(
                    "Enter WP number(s) to delete — comma-separated only:\n"
                    "(e.g., WP1, WP3)\n"
                    "Ranges (WP1-WP3) and space-separated entries are not supported."
                )
            )
            self._entry_edit = QLineEdit()
            self._entry_edit.setPlaceholderText("WP1, WP3")
            root.addWidget(self._entry_edit)

            self._error_label = QLabel("")
            self._error_label.setStyleSheet("color: red;")
            root.addWidget(self._error_label)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_commit(self) -> None:
            """Parse and validate WP input, confirm deletion."""
            import re  # noqa: PLC0415
            raw = self._entry_edit.text().strip()

            # Reject ranges or space-only separators.
            if re.search(r"WP\s*\d+\s*-\s*WP\s*\d+", raw, re.IGNORECASE):
                self._error_label.setText(
                    "Ranges (e.g., WP1-WP3) are not supported. Use comma-separated list."
                )
                return

            parts = [p.strip() for p in raw.split(",") if p.strip()]
            if not parts:
                self._error_label.setText("Please enter at least one WP number.")
                return

            wp_numbers = []
            for part in parts:
                m = re.match(r"^WP(\d+)$", part, re.IGNORECASE)
                if not m:
                    self._error_label.setText(
                        f"Invalid WP format: {part!r}. Expected WP<number>."
                    )
                    return
                wp_numbers.append(int(m.group(1)))

            _log.warning(
                "DeleteWorkPackageDialog: WP deletion deferred to M10 service layer. "
                "WPs: %s",
                wp_numbers,
            )
            self.accept()

    # ------------------------------------------------------------------
    # EditWorkPackageDialog
    # ------------------------------------------------------------------

    class EditWorkPackageDialog(QDialog):  # type: ignore[misc]
        """Edit values in partner/WP intersections (§9.3 Edit Work Package).

        Args:
            partner_names: List of partner sheet names.
            wp_count: Current work package count.
            parent: Optional parent widget.

        Example::

            dialog = EditWorkPackageDialog(["P1 Coordinator", "P2 ACME"], 3, parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            partner_names: list[str],
            wp_count: int,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise EditWorkPackageDialog."""
            super().__init__(parent)
            self._partner_names = partner_names
            self._wp_count = wp_count
            self.setWindowTitle("Edit Work Package")
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the partner/WP selection + editing UI."""
            root = QVBoxLayout(self)

            root.addWidget(QLabel("Select partners to edit:"))
            self._partner_list = QListWidget()
            self._partner_list.setSelectionMode(
                QListWidget.SelectionMode.MultiSelection
            )
            for name in self._partner_names:
                self._partner_list.addItem(name)
            root.addWidget(self._partner_list)

            root.addWidget(QLabel("Select work packages to edit:"))
            self._wp_list = QListWidget()
            self._wp_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
            for i in range(1, self._wp_count + 1):
                self._wp_list.addItem(f"WP{i}")
            root.addWidget(self._wp_list)

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_commit)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _on_commit(self) -> None:
            """Commit WP value edits."""
            _log.warning(
                "EditWorkPackageDialog: WP edit commit deferred to M10 service layer."
            )
            self.accept()

    # ------------------------------------------------------------------
    # RestoreDialog
    # ------------------------------------------------------------------

    class RestoreDialog(QDialog):  # type: ignore[misc]
        """Restore workbook from a backup — newest-first list (§9.3 Restore).

        Args:
            workbook_path: Path to the currently open workbook (used to find
                matching backups in ``/app/backups/``).
            parent: Optional parent widget.

        Example::

            dialog = RestoreDialog(Path("/app/workbooks/budget.xlsx"), parent=win)
            dialog.exec()
        """

        def __init__(
            self,
            workbook_path: Path,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise RestoreDialog."""
            super().__init__(parent)
            self._workbook_path = workbook_path
            self.setWindowTitle("Restore from Backup")
            self.setMinimumWidth(480)
            self._backups: list[Path] = []
            self._build_ui()

        def _build_ui(self) -> None:
            """Build the backup list and confirmation UI."""
            root = QVBoxLayout(self)

            root.addWidget(
                QLabel(f"Available backups for: <b>{self._workbook_path.name}</b>")
            )
            self._backup_list = QListWidget()
            root.addWidget(self._backup_list)

            self._load_backups()

            root.addWidget(
                QLabel(
                    "<i>Restoring will first create an automatic backup of the "
                    "current workbook state.</i>"
                )
            )

            btns = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel
            )
            btns.accepted.connect(self._on_restore)
            btns.rejected.connect(self.reject)
            root.addWidget(btns)

        def _load_backups(self) -> None:
            """Populate the backup list sorted newest-first."""
            stem = self._workbook_path.stem
            try:
                all_backups = sorted(
                    _APP_BACKUPS_DIR.glob(f"{stem}_backup_*.xlsx"),
                    key=lambda p: p.stat().st_mtime,
                    reverse=True,
                )
            except Exception:  # noqa: BLE001
                all_backups = []

            self._backups = all_backups
            self._backup_list.clear()
            for backup in self._backups:
                self._backup_list.addItem(backup.name)

            if not self._backups:
                self._backup_list.addItem("(No backups found)")

        def _on_restore(self) -> None:
            """Confirm and execute restore."""
            row = self._backup_list.currentRow()
            if row < 0 or row >= len(self._backups):
                QMessageBox.warning(
                    self, "Restore", "Please select a backup to restore from."
                )
                return

            selected = self._backups[row]
            confirm = QMessageBox.question(
                self,
                "Confirm Restore",
                "Restoring this backup will overwrite the current workbook.\n"
                "All unsaved changes will be lost.\n\nProceed?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if confirm != QMessageBox.StandardButton.Yes:
                return

            _log.warning(
                "RestoreDialog: pre-restore backup + file replace deferred to M10 "
                "service layer. Selected backup: %s",
                selected,
            )
            QMessageBox.information(
                self,
                "Restore",
                f"Restore scheduled from:\n{selected}\n\n"
                "(BackupService integration deferred to M10 service layer.)",
            )
            self.accept()

else:
    # Stubs when PyQt6 is unavailable.

    class _PyQt6Stub:  # type: ignore[no-redef]
        """Raise ImportError if PyQt6 is not installed."""

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise ImportError("PyQt6 is required for file dialogs.")

    BackupDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    CloneDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    CompareDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    CreateFromTemplateDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    CreateFromScratchDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    AddPartnerDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    EditPartnerDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    DeletePartnerDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    AddWorkPackageDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    DeleteWorkPackageDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    EditWorkPackageDialog = _PyQt6Stub  # type: ignore[misc,assignment]
    RestoreDialog = _PyQt6Stub  # type: ignore[misc,assignment]
