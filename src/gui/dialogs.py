"""
Dialog boxes and forms for user input.

Provides :class:`ProjectSettingsDialog` and :class:`AboutDialog`
as PyQt6 QDialog subclasses plus re-exports from :mod:`.progress_dialog`.

Example usage::

    from gui.dialogs import ProjectSettingsDialog
    dlg = ProjectSettingsDialog(parent)
    if dlg.exec():
        settings = dlg.result
"""
import logging
from typing import Dict, Any, Optional

from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QLabel,
    QLineEdit, QVBoxLayout, QPushButton, QWidget,
)
from PyQt6.QtCore import Qt

from .progress_dialog import (
    ProgressDialog, ProgressContext, ThreadedProgressOperation,
    show_progress_for_operation, create_progress_dialog,
)

logger = logging.getLogger(__name__)

__all__ = [
    "ProjectSettingsDialog",
    "AboutDialog",
    "ProgressDialog",
    "ProgressContext",
    "ThreadedProgressOperation",
    "show_progress_for_operation",
    "create_progress_dialog",
]


class ProjectSettingsDialog(QDialog):
    """Dialog for entering project settings.

    Args:
        parent: Parent widget.

    Attributes:
        result: ``{"title": str}`` on acceptance, ``None`` if cancelled.

    Example::

        dlg = ProjectSettingsDialog(parent)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            print(dlg.result["title"])
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Project Settings")
        self.setFixedSize(400, 120)
        self.result: Optional[Dict[str, Any]] = None

        layout = QFormLayout(self)

        self._title_edit = QLineEdit()
        layout.addRow("Project Title:", self._title_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self._on_cancel)
        layout.addRow(buttons)

    def _on_ok(self) -> None:
        """Accept the dialog and store result."""
        self.result = {"title": self._title_edit.text()}
        self.accept()

    def _on_cancel(self) -> None:
        """Reject the dialog and clear result."""
        self.result = None
        self.reject()


class AboutDialog(QDialog):
    """Dialog showing application information.

    Args:
        parent: Parent widget.
        version: Application version string.

    Example::

        dlg = AboutDialog(parent, "1.0.0")
        dlg.exec()
    """

    def __init__(self, parent: Optional[QWidget] = None,
                 version: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle("About Project Budgetinator")
        self.setFixedSize(320, 180)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_lbl = QLabel("Project Budgetinator")
        font = title_lbl.font()
        font.setPointSize(14)
        font.setBold(True)
        title_lbl.setFont(font)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_lbl)

        version_lbl = QLabel(f"Version {version}")
        version_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_lbl)

        copy_lbl = QLabel("© 2024 Your Name")
        copy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copy_lbl.setStyleSheet("font-size: 8pt;")
        layout.addWidget(copy_lbl)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setFixedWidth(80)
        layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)
