"""
Developer tools and debug helpers.

Provides :class:`DebugConsole`, :func:`not_implemented_yet`,
:func:`popup_notice`, and other dev-only utilities.

Example usage::

    from devtools import DebugConsole, popup_notice
    console = DebugConsole()
    console.show()
"""
import logging
import time
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QTextEdit, QPushButton, QVBoxLayout, QWidget,
    QMessageBox,
)
from PyQt6.QtGui import QFont, QTextCursor
from PyQt6.QtCore import Qt

logger = logging.getLogger(__name__)

# Enable this during development; turn off in production
DEVMODE = True


class DebugConsole(QDialog):
    """Floating debug console for development use.

    Displays timestamped log messages in a scrolling text area.
    Closing the window hides rather than destroys it.

    Args:
        parent: Optional parent widget.

    Example::

        console = DebugConsole()
        console.log("Application started")
        console.show()
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent, Qt.WindowType.Tool)
        self.setWindowTitle("Debug Console")
        self.resize(500, 300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self._textbox = QTextEdit()
        self._textbox.setReadOnly(True)
        self._textbox.setFont(QFont("Courier", 10))
        self._textbox.setStyleSheet(
            "background-color: #1e1e1e; color: #00ff00;"
        )
        layout.addWidget(self._textbox)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.hide)
        layout.addWidget(close_btn)

    def closeEvent(self, event) -> None:  # noqa: N802
        """Override close to hide rather than destroy."""
        event.ignore()
        self.hide()

    def log(self, msg: str) -> None:
        """Append a timestamped message to the console.

        Args:
            msg: Message text to append.

        Example::

            console.log("File opened successfully")
        """
        timestamp = time.strftime("%H:%M:%S")
        self._textbox.append(f"[{timestamp}] {msg}")
        cursor = self._textbox.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self._textbox.setTextCursor(cursor)


def not_implemented_yet(feature_name: str = "") -> None:
    """Log and notify that a feature is not yet implemented.

    In DEVMODE also shows a popup.  Safe to call in production
    (popup suppressed, only logs).

    Args:
        feature_name: Human-readable name of the missing feature.

    Example::

        not_implemented_yet("Export to PDF")
    """
    msg = f"Feature '{feature_name}' is not implemented yet. Skipping..."
    if DEVMODE:
        print(f"[NOTICE] {msg}")
        popup_notice("Feature Incomplete", msg)
        logging.warning(msg)


def dev_breakpoint(feature_name: str = "") -> None:
    """Pause execution in DEVMODE for manual inspection.

    Args:
        feature_name: Label identifying the breakpoint location.

    Example::

        dev_breakpoint("before_save")
    """
    if DEVMODE:
        print(f"[BREAKPOINT] Paused at: {feature_name}")
        input("Press Enter to continue...")


def dev_log(message: str) -> None:
    """Emit a DEV LOG entry to the standard logger in DEVMODE.

    Args:
        message: Message to log.

    Example::

        dev_log("Loaded 42 rows")
    """
    if DEVMODE:
        logging.info(f"[DEV LOG] {message}")


def banner(text: str) -> None:
    """Print a visually prominent banner in DEVMODE.

    Args:
        text: Banner text.

    Example::

        banner("Starting batch operation")
    """
    if DEVMODE:
        print("\n" + "=" * 50)
        print(f"  {text}")
        print("=" * 50)


def warn_once(msg_key: str, storage: Optional[set] = None) -> None:
    """Print *msg_key* exactly once, tracked via *storage*.

    Args:
        msg_key: Message / key string to display.
        storage: Set used to track already-printed keys.
            Pass a persistent set for true deduplication.

    Example::

        _seen: set = set()
        warn_once("Config missing", _seen)
        warn_once("Config missing", _seen)  # not printed again
    """
    if storage is None:
        storage = set()
    if msg_key not in storage:
        print(f"[NOTICE ONCE] {msg_key}")
        storage.add(msg_key)


def popup_notice(
    title: str = "Work in Progress",
    msg: str = "This feature is not implemented yet.",
) -> None:
    """Show an informational popup using QMessageBox.

    Safe to call even if no QApplication is running (falls back to
    logging only).

    Args:
        title: Dialog window title.
        msg: Message body.

    Example::

        popup_notice("Notice", "This will be ready in M10.")
    """
    try:
        QMessageBox.information(None, title, msg)
    except Exception:  # noqa: BLE001
        logger.info("popup_notice: %s - %s", title, msg)
