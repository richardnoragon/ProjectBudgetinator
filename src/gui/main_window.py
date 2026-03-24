"""MainWindow: canonical PyQt6 main application window for ProjectBudgetinator.

Provides the top-level ``QMainWindow`` subclass. All Tkinter-era GUI modules
are replaced by this and the other canonical PyQt6 modules at M8.

Full implementation in M8 (Tkinter → PyQt6 migration milestone).
Canonical import form:
    from src.gui.main_window import MainWindow
"""

from __future__ import annotations

try:
    import src.devtools as _devtools  # noqa: F401 — conditional dev import (§P-10)
    _DEVTOOLS_AVAILABLE = True
except ImportError:
    _DEVTOOLS_AVAILABLE = False

try:
    from PyQt6.QtWidgets import QMainWindow
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]


if _PYQT6_AVAILABLE:
    class MainWindow(QMainWindow):  # type: ignore[misc]
        """Top-level application window for ProjectBudgetinator.

        Hosts the toolbar, menu bar, status bar, and central ``TableView``
        widget. Manages the open-workbook state and coordinates with the
        ``Workbook`` instance.

        At M2 this is a structural stub. Full implementation in M8.

        Example::

            app = App(sys.argv)
            window = MainWindow()
            window.show()
            app.exec()
        """

        def __init__(self) -> None:
            """Initialise the MainWindow stub."""
            super().__init__()
            self.setWindowTitle("ProjectBudgetinator")
else:
    class MainWindow:  # type: ignore[no-redef]
        """Stub MainWindow when PyQt6 is not importable."""

        def __init__(self) -> None:
            """Initialise stub MainWindow."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")
