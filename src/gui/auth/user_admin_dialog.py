"""
UserAdminDialog (PyQt6 stub — full implementation M10).
"""
import logging
from typing import Optional

from PyQt6.QtWidgets import QDialog, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt

logger = logging.getLogger(__name__)


class UserAdminDialog(QDialog):
    """UserAdminDialog dialog (stub — full implementation M10).

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("User Administration")
        self.resize(400, 300)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "UserAdminDialog — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logger.warning("UserAdminDialog: full implementation deferred to M10")
