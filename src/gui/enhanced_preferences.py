"""
Enhanced preferences dialog (PyQt6 stub — full implementation M10).
"""
import logging
from typing import Optional

from PyQt6.QtWidgets import QDialog, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt

logger = logging.getLogger(__name__)


class EnhancedPreferencesDialog(QDialog):
    """Enhanced application preferences dialog (stub — full UI in M10).

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Enhanced Preferences")
        self.resize(600, 500)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "Enhanced Preferences — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logger.warning("EnhancedPreferencesDialog: full implementation deferred to M10")
