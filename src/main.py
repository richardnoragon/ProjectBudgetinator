"""ProjectBudgetinator Main Application Module.

PyQt6 QApplication entry-point for ProjectBudgetinator.

This module replaces the Tkinter-era ``ProjectBudgetinator`` class with a lean
PyQt6 bootstrap that:

* Instantiates ``App`` (the ``QApplication`` subclass from :mod:`src.core.error`)
  so that the global exception handler is active from the first event delivered.
* Installs ``sys.excepthook`` as a secondary crash-handler for exceptions raised
  outside the Qt event loop (e.g., during module-level imports).
* Delegates the startup sequence to :func:`_run_startup` — a placeholder until
  the full sequence is implemented in M9.

The Tkinter-era class ``ProjectBudgetinator`` and all ``tkinter`` imports have
been removed in M8 (Tkinter → PyQt6 Full Migration).

Example::

    # Run the application directly:
    python src/main.py

Note:
    Requires PyQt6.  GUI modules (main window, menus, dialogs) are initialised
    inside ``_run_startup``; their full implementation is in M9 / M10.
"""

from __future__ import annotations

import logging
import sys
import os

# Ensure ``src/`` is on sys.path when run directly (python src/main.py).
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.error import App, crash_dialog
from logger import setup_logging, get_structured_logger
from version import full_version_string

_log = get_structured_logger("ProjectBudgetinator.main")

# Application config defaults (retained for M9 startup-sequence consumers).
DEFAULT_USER_CONFIG: dict[str, object] = {
    "theme": "light",
    "welcome_screen": True,
    "startup_diagnostic": "verbose",
}

DEFAULT_BACKUP_CONFIG: dict[str, object] = {
    "frequency": "daily",
    "keep_versions": 5,
}

DEFAULT_DIAGNOSTIC_CONFIG: dict[str, object] = {
    "debug_mode": False,
    "log_level": "INFO",
}

# File type constants retained for M10 (file-open dialogs).
EXCEL_FILETYPES = [("Excel files", "*.xlsx;*.xls"), ("All files", "*.*")]
EXCEL_DEFAULT_EXT = ".xlsx"


def _install_excepthook(app: App) -> None:
    """Install ``sys.excepthook`` as a secondary crash handler.

    ``App.notify()`` handles exceptions inside the Qt event loop; this hook
    catches exceptions raised *outside* the loop (e.g., during top-level
    imports) so they also produce a crash dialog instead of a raw traceback.

    Args:
        app: The running ``App`` instance (retained for future use — e.g., to
             call ``app.exit()`` after showing the dialog).

    Example::

        _install_excepthook(app)
    """
    def _hook(exc_type, exc_value, exc_tb):  # noqa: ANN001
        import traceback as _tb
        msg = "".join(_tb.format_exception(exc_type, exc_value, exc_tb))
        _log.critical("Unhandled exception via sys.excepthook:\n%s", msg)
        crash_dialog("ERR-0000", str(exc_value))
        sys.exit(1)

    sys.excepthook = _hook


def _run_startup(app: App) -> int:
    """Execute the application startup sequence (placeholder for M9).

    In M9 this function will run the Phase-1 and Phase-2 heal sequences, show
    the startup-checklist widget, collect the username, and open the main
    window.  For M8 it just opens a minimal :class:`MainWindow` so the
    application skeleton is runnable.

    Args:
        app: The running ``App`` instance.

    Returns:
        Exit code from ``app.exec()``.

    Example::

        sys.exit(_run_startup(app))
    """
    try:
        from gui.main_window import MainWindow
    except ImportError as exc:
        crash_dialog("ERR-0001", f"Failed to import MainWindow: {exc}")
        return 1

    setup_logging()
    _log.info(
        "ProjectBudgetinator starting",
        extra={"version": full_version_string()},
    )

    window = MainWindow()
    window.show()
    return app.exec()


def main() -> None:
    """Application entry point.

    Creates the ``App`` instance, installs the excepthook, and runs the startup
    sequence.  ``sys.exit`` is called with the return value of ``app.exec()``.

    Example::

        main()
    """
    app = App(sys.argv)
    _install_excepthook(app)
    sys.exit(_run_startup(app))


if __name__ == "__main__":
    main()
