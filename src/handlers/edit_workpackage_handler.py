import logging
from PyQt6.QtWidgets import QDialog, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt



class EditWorkpackageDialog(QDialog):
    """PyQt6 stub for EditWorkpackageDialog — full implementation in M10.

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent=None, *args, **kwargs) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Workpackage")
        self.result = None
        self.resize(400, 300)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "EditWorkpackageDialog — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logging.getLogger(__name__).warning(
            "EditWorkpackageDialog: full implementation deferred to M10"
        )
