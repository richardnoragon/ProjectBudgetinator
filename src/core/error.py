"""Core error handling and QApplication subclass for ProjectBudgetinator.

Provides ``App`` (QApplication subclass) with a global exception handler that
logs unhandled exceptions and shows a crash dialog. Provides ``crash_dialog``
for displaying fatal error pop-ups with an ERR-NNNN error code.

Canonical import form::

    from src.core.error import App, crash_dialog
"""

from __future__ import annotations

import logging
import sys
from typing import Any

try:
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from PyQt6.QtCore import QObject
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment] — graceful degradation

try:
    import src.devtools as _devtools  # noqa: F401 — conditional dev import (§P-10)
    _DEVTOOLS_AVAILABLE = True
except ImportError:
    _DEVTOOLS_AVAILABLE = False

_log = logging.getLogger(__name__)


def crash_dialog(error_code: str, message: str) -> None:
    """Show a modal crash dialog with an error code and message.

    Creates a ``QMessageBox`` with the given *error_code* and *message*.
    If PyQt6 is unavailable the error is written to stderr and the process
    exits with code 1 immediately.

    Args:
        error_code: ERR-NNNN style code from ``docs/error_codes.md``.
        message: Human-readable description of the fatal error.

    Example::

        crash_dialog("ERR-0001", "Template integrity check failed.")
    """
    full_message = f"[{error_code}] {message}"
    _log.critical("crash_dialog: %s", full_message)

    if not _PYQT6_AVAILABLE:
        print(f"FATAL: {full_message}", file=sys.stderr)
        sys.exit(1)

    # Build a blocking message box.
    box = QMessageBox()
    box.setWindowTitle(f"Fatal Error — {error_code}")
    box.setText(message)
    box.setDetailedText(f"Error code: {error_code}")
    box.setIcon(QMessageBox.Icon.Critical)
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.exec()


if _PYQT6_AVAILABLE:
    class App(QApplication):  # type: ignore[misc]
        """QApplication subclass with a global exception handler.

        Overrides ``notify()`` to catch ``BaseException`` (not just
        ``Exception``) so that ``KeyboardInterrupt``, ``SystemExit``, and other
        base exceptions are captured before they silently terminate the process.
        On any unhandled exception: structured log at CRITICAL, ``crash_dialog()``,
        then ``sys.exit(1)`` (§6.5).

        Example::

            import sys
            from src.core.error import App
            app = App(sys.argv)
        """

        def notify(self, receiver: QObject, event: Any) -> bool:  # type: ignore[override]
            """Override QApplication.notify to capture unhandled BaseException.

            Args:
                receiver: The QObject receiving the event.
                event: The QEvent being delivered.

            Returns:
                True if the event was handled; False otherwise.
            """
            try:
                return super().notify(receiver, event)
            except BaseException as exc:  # noqa: BLE001 — §6.5 mandate: must be BaseException
                _log.critical(
                    "Unhandled exception in App.notify: %s: %s",
                    type(exc).__name__,
                    exc,
                    exc_info=True,
                )
                crash_dialog("ERR-0000", str(exc))
                sys.exit(1)
else:
    # Fallback for environments where PyQt6 is not installed (e.g., CI without display).
    class App:  # type: ignore[no-redef]
        """Stub App class when PyQt6 is not importable."""

        def __init__(self, argv: list[str]) -> None:
            """Initialise stub App."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")
