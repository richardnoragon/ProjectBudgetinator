"""Help window for ProjectBudgetinator.

Implements the §9.1 Help menu pop-up.  The window is a **non-modal,
independent top-level pop-up** — not embedded in the main window and not
modal (§9.1 mandate).

Canonical import form::

    from src.gui.help_window import HelpWindow, show_help_window
"""

from __future__ import annotations

import logging
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Help content
# ---------------------------------------------------------------------------

_HELP_TITLE = "ProjectBudgetinator — Help"

_HELP_BODY = """\
<h2>ProjectBudgetinator Help</h2>

<h3>Getting Started</h3>
<p>ProjectBudgetinator is a budget management application for tracking project
partners, work-packages, and financial figures in structured Excel workbooks.</p>

<h3>Opening a Workbook</h3>
<p>Use <b>File → Open</b> (Ctrl+O) to open an existing Excel workbook.
A versioned backup is created automatically before the file is opened for editing.</p>

<h3>Adding Partners</h3>
<p>Use <b>Project → Add Partner</b> to add a new partner to the current workbook.
Partners correspond to worksheet tabs labelled P2–P20.</p>

<h3>Adding Work Packages</h3>
<p>Use <b>Project → Add Work Package</b> to define cost categories and totals.
Work packages are tracked across all partner sheets.</p>

<h3>Budget Overview</h3>
<p>Use <b>Tools → Update Budget Overview</b> to refresh the aggregated
budget overview sheet with the latest partner and work-package data.</p>

<h3>Preferences</h3>
<p>Open <b>Preferences</b> from the menu bar to configure the application
theme, startup behaviour, undo depth, and other settings.</p>

<h3>Keyboard Shortcuts</h3>
<ul>
  <li><b>Ctrl+O</b> — Open file</li>
  <li><b>Ctrl+S</b> — Save file</li>
  <li><b>Ctrl+Z</b> — Undo last edit</li>
  <li><b>Ctrl+Y</b> — Redo last undone edit</li>
  <li><b>Ctrl+Q</b> — Quit application</li>
</ul>

<h3>Support</h3>
<p>For issues or feature requests, refer to the project repository or contact
the development team.</p>
"""


# ---------------------------------------------------------------------------
# Help window widget
# ---------------------------------------------------------------------------


class HelpWindow(QWidget):
    """Non-modal, independent top-level Help pop-up (§9.1).

    Displays the definitive Help content in a scrollable window.
    The window is shown as a top-level widget (not embedded in main window,
    not modal) per §9.1 mandate.

    Example::

        window = HelpWindow()
        window.show()
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialise the Help window.

        Args:
            parent: Optional parent widget.

        Example::

            window = HelpWindow()
        """
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle(_HELP_TITLE)
        self.setMinimumSize(500, 400)
        self.resize(560, 480)

        layout = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QLabel(_HELP_BODY)
        content.setWordWrap(True)
        content.setOpenExternalLinks(False)
        content.setTextFormat(Qt.TextFormat.RichText)
        content.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        content.setMargin(12)

        scroll.setWidget(content)
        layout.addWidget(scroll)

        close_btn = QPushButton("Close")
        close_btn.setFixedWidth(90)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        _log.debug("HelpWindow opened")

    def closeEvent(self, event) -> None:  # type: ignore[override]
        """Hide instead of destroying; allows re-opening without recreation.

        Args:
            event: QCloseEvent from Qt.

        Example::

            window.close()  # hides; does not delete the widget
        """
        event.accept()
        _log.debug("HelpWindow closed")


# ---------------------------------------------------------------------------
# Module-level singleton helper
# ---------------------------------------------------------------------------

_help_window_instance: Optional[HelpWindow] = None


def show_help_window(parent: Optional[QWidget] = None) -> HelpWindow:
    """Show (or raise) the singleton Help window.

    Creates the window on first call; subsequent calls raise and activate it.

    Args:
        parent: Optional parent widget (used only during first creation).

    Returns:
        The ``HelpWindow`` instance.

    Example::

        from gui.help_window import show_help_window
        show_help_window()
    """
    global _help_window_instance  # noqa: PLW0603
    if _help_window_instance is None or not _help_window_instance.isVisible():
        _help_window_instance = HelpWindow(parent)
    _help_window_instance.show()
    _help_window_instance.raise_()
    _help_window_instance.activateWindow()
    return _help_window_instance
