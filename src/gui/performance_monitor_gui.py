"""
Performance monitor dialog (PyQt6 stub — full implementation M10).
"""
import logging
from typing import Optional

from PyQt6.QtWidgets import QDialog, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt

logger = logging.getLogger(__name__)


class PerformanceMonitorDialog(QDialog):
    """Performance monitor with charts (stub — full implementation M10).

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Performance Monitor")
        self.resize(700, 500)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "Performance Monitor — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logger.warning("PerformanceMonitorDialog: full implementation deferred to M10")
