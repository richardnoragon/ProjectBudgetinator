"""MainWindow: canonical PyQt6 main application window for ProjectBudgetinator.

Provides the top-level ``QMainWindow`` subclass.  Integrates the menu bar,
toolbar, status bar, and central widget.  The Help menu action opens the
non-modal :class:`~gui.help_window.HelpWindow` pop-up (§9.1).

Canonical import form::

    from src.gui.main_window import MainWindow
"""

from __future__ import annotations

import logging

try:
    import src.devtools as _devtools  # noqa: F401 — conditional dev import (§P-10)
    _DEVTOOLS_AVAILABLE = True
except ImportError:
    _DEVTOOLS_AVAILABLE = False

try:
    from PyQt6.QtWidgets import (
        QMainWindow,
        QLabel,
        QMenuBar,
        QMenu,
        QStatusBar,
    )
    from PyQt6.QtGui import QAction, QKeySequence
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]

_log = logging.getLogger(__name__)


if _PYQT6_AVAILABLE:
    class MainWindow(QMainWindow):  # type: ignore[misc]
        """Top-level application window for ProjectBudgetinator.

        Hosts the toolbar, menu bar, status bar, and central placeholder widget.
        Manages the open-workbook state and coordinates with the handler layer.

        Example::

            app = App(sys.argv)
            window = MainWindow()
            window.show()
            app.exec()
        """

        def __init__(self) -> None:
            """Initialise the MainWindow with menu bar and status bar."""
            super().__init__()
            self.setWindowTitle("ProjectBudgetinator")
            self.setMinimumSize(900, 600)
            self._help_window = None  # lazy singleton

            self._setup_menu_bar()
            self._setup_status_bar()
            self._setup_central_widget()

            _log.info("MainWindow initialised")

        # ------------------------------------------------------------------
        # Setup helpers
        # ------------------------------------------------------------------

        def _setup_menu_bar(self) -> None:
            """Build the canonical §9.1 menu bar (File | Preferences | Tools | Help).

            Example::

                self._setup_menu_bar()
            """
            mb: QMenuBar = self.menuBar()

            # -- File menu --------------------------------------------------
            file_menu: QMenu = mb.addMenu("&File")

            open_action = QAction("&Open…", self)
            open_action.setShortcut(QKeySequence.StandardKey.Open)
            open_action.triggered.connect(self._on_file_open)
            file_menu.addAction(open_action)

            save_action = QAction("&Save", self)
            save_action.setShortcut(QKeySequence.StandardKey.Save)
            save_action.triggered.connect(self._on_file_save)
            file_menu.addAction(save_action)

            save_as_action = QAction("Save &As…", self)
            save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
            save_as_action.triggered.connect(self._on_file_save_as)
            file_menu.addAction(save_as_action)

            file_menu.addSeparator()

            new_action = QAction("&New", self)
            new_action.setShortcut(QKeySequence.StandardKey.New)
            new_action.triggered.connect(self._on_file_new)
            file_menu.addAction(new_action)

            file_menu.addSeparator()

            quit_action = QAction("&Quit", self)
            quit_action.setShortcut(QKeySequence("Ctrl+Q"))
            quit_action.triggered.connect(self.close)
            file_menu.addAction(quit_action)

            # -- Preferences menu -------------------------------------------
            prefs_menu: QMenu = mb.addMenu("&Preferences")

            prefs_action = QAction("&Preferences…", self)
            prefs_action.triggered.connect(self._on_preferences)
            prefs_menu.addAction(prefs_action)

            # -- Tools menu -------------------------------------------------
            tools_menu: QMenu = mb.addMenu("&Tools")

            budget_action = QAction("Update &Budget Overview", self)
            budget_action.triggered.connect(self._on_update_budget_overview)
            tools_menu.addAction(budget_action)

            pm_action = QAction("Update &PM Overview", self)
            pm_action.triggered.connect(self._on_update_pm_overview)
            tools_menu.addAction(pm_action)

            tools_menu.addSeparator()

            perf_action = QAction("Performance &Monitor", self)
            perf_action.triggered.connect(self._on_performance_monitor)
            tools_menu.addAction(perf_action)

            # -- Help menu --------------------------------------------------
            help_menu: QMenu = mb.addMenu("&Help")

            help_action = QAction("&Help", self)
            help_action.setShortcut(QKeySequence.StandardKey.HelpContents)
            help_action.triggered.connect(self._on_show_help)
            help_menu.addAction(help_action)

            help_menu.addSeparator()

            about_action = QAction("&About", self)
            about_action.triggered.connect(self._on_about)
            help_menu.addAction(about_action)

        def _setup_status_bar(self) -> None:
            """Initialise the main window status bar.

            Example::

                self._setup_status_bar()
            """
            status_bar: QStatusBar = QStatusBar(self)
            self.setStatusBar(status_bar)
            status_bar.showMessage("Ready")

        def _setup_central_widget(self) -> None:
            """Set a placeholder central widget (full implementation in M10).

            Example::

                self._setup_central_widget()
            """
            placeholder = QLabel("Open a workbook to begin (File → Open).")
            placeholder.setAlignment(
                __import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter
            )
            self.setCentralWidget(placeholder)

        # ------------------------------------------------------------------
        # Menu action handlers (stubs — full implementation M10)
        # ------------------------------------------------------------------

        def _on_file_open(self) -> None:
            """Handle File → Open (stub; full implementation M10).

            Example::

                self._on_file_open()
            """
            _log.warning("File → Open: full implementation deferred to M10")

        def _on_file_save(self) -> None:
            """Handle File → Save (stub; full implementation M10).

            Example::

                self._on_file_save()
            """
            _log.warning("File → Save: full implementation deferred to M10")

        def _on_file_save_as(self) -> None:
            """Handle File → Save As (stub; full implementation M10).

            Example::

                self._on_file_save_as()
            """
            _log.warning("File → Save As: full implementation deferred to M10")

        def _on_file_new(self) -> None:
            """Handle File → New (stub; full implementation M10).

            Example::

                self._on_file_new()
            """
            _log.warning("File → New: full implementation deferred to M10")

        def _on_preferences(self) -> None:
            """Handle Preferences → Preferences (stub; full implementation M10).

            Example::

                self._on_preferences()
            """
            _log.warning("Preferences: full implementation deferred to M10")

        def _on_update_budget_overview(self) -> None:
            """Handle Tools → Update Budget Overview (stub; full implementation M10).

            Example::

                self._on_update_budget_overview()
            """
            _log.warning("Update Budget Overview: full implementation deferred to M10")

        def _on_update_pm_overview(self) -> None:
            """Handle Tools → Update PM Overview (stub; full implementation M10).

            Example::

                self._on_update_pm_overview()
            """
            _log.warning("Update PM Overview: full implementation deferred to M10")

        def _on_performance_monitor(self) -> None:
            """Handle Tools → Performance Monitor (stub; full implementation M10).

            Example::

                self._on_performance_monitor()
            """
            _log.warning("Performance Monitor: full implementation deferred to M10")

        def _on_show_help(self) -> None:
            """Open the non-modal Help window (§9.1).

            Example::

                self._on_show_help()
            """
            from gui.help_window import show_help_window  # noqa: PLC0415
            show_help_window(parent=self)

        def _on_about(self) -> None:
            """Show About dialog (stub; full implementation M10).

            Example::

                self._on_about()
            """
            from PyQt6.QtWidgets import QMessageBox  # noqa: PLC0415
            from version import full_version_string  # noqa: PLC0415
            QMessageBox.information(
                self,
                "About ProjectBudgetinator",
                f"ProjectBudgetinator\nVersion: {full_version_string()}",
            )

else:
    class MainWindow:  # type: ignore[no-redef]
        """Stub MainWindow when PyQt6 is not importable."""

        def __init__(self) -> None:
            """Initialise stub MainWindow."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")

