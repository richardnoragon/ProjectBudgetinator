"""Core error handling and QApplication subclass for ProjectBudgetinator.

Provides ``App`` (QApplication subclass) with a global exception handler that
logs unhandled exceptions and shows a crash dialog. Provides ``crash_dialog``
for displaying fatal error pop-ups with an ERR-NNNN error code.

Full implementation in M5 (core modules milestone). Canonical import form:
    from src.core.error import App, crash_dialog
"""

from __future__ import annotations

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


def crash_dialog(error_code: str, message: str) -> None:
    """Show a modal crash dialog with an error code and message.

    Creates a ``QMessageBox`` with the given *error_code* and *message* then
    calls ``sys.exit(1)`` after the user acknowledges the dialog.

    Args:
        error_code: ERR-NNNN style code from ``docs/error_codes.md``.
        message: Human-readable description of the fatal error.

    Example::

        crash_dialog("ERR-0001", "Template integrity check failed.")
    """
    raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub


if _PYQT6_AVAILABLE:
    class App(QApplication):  # type: ignore[misc]
        """QApplication subclass with a global exception handler.

        Overrides ``notify()`` to catch ``BaseException`` (not just
        ``Exception``) so that ``KeyboardInterrupt``, ``SystemExit``, and other
        base exceptions are captured before they silently terminate the process.
        On any unhandled exception: structured log at CRITICAL, ``crash_dialog()``,
        then ``sys.exit(1)`` (§6.5).

        Full override implemented in M5.
        """

        def notify(self, receiver: QObject, event: Any) -> bool:  # type: ignore[override]
            """Override QApplication.notify to capture unhandled BaseException.

            Args:
                receiver: The QObject receiving the event.
                event: The QEvent being delivered.

            Returns:
                True if the event was handled; False otherwise.
            """
            raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub
else:
    # Fallback for environments where PyQt6 is not installed (e.g., CI without display).
    class App:  # type: ignore[no-redef]
        """Stub App class when PyQt6 is not importable."""

        def __init__(self, argv: list[str]) -> None:
            """Initialise stub App."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")
