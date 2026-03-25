"""
Main window factory helpers for PyQt6.

Provides create_main_window(), create_status_bar(), create_toolbar(),
and setup_gui() as thin wrappers used during the M8→M9 migration.
Full window implementation lives in M9 (startup sequence milestone).

Example usage::

    from gui.window import create_main_window, setup_gui
    window = create_main_window()
    components = setup_gui(window)
"""
import logging
from typing import Dict, Any, Optional

from PyQt6.QtWidgets import (
    QMainWindow, QStatusBar, QToolBar, QWidget, QLabel
)

logger = logging.getLogger(__name__)


def create_main_window() -> QMainWindow:
    """Create and return the main application window.

    Returns:
        QMainWindow: Configured main window instance (not yet shown).

    Example::

        window = create_main_window()
        window.show()
    """
    window = QMainWindow()
    window.setWindowTitle("Project Budgetinator")
    window.resize(1024, 768)
    logger.debug("Main window created")
    return window


def create_status_bar(window: QMainWindow) -> QStatusBar:
    """Create and attach a status bar to *window*.

    Args:
        window: The QMainWindow to attach the status bar to.

    Returns:
        QStatusBar: The created status bar.

    Example::

        bar = create_status_bar(window)
        bar.showMessage("Ready")
    """
    status_bar = QStatusBar()
    window.setStatusBar(status_bar)
    status_bar.showMessage("Ready")
    logger.debug("Status bar created")
    return status_bar


def create_toolbar(window: QMainWindow) -> QToolBar:
    """Create and attach a toolbar to *window*.

    Args:
        window: The QMainWindow to attach the toolbar to.

    Returns:
        QToolBar: The created toolbar.

    Example::

        toolbar = create_toolbar(window)
    """
    toolbar = QToolBar("Main Toolbar")
    window.addToolBar(toolbar)
    logger.debug("Toolbar created")
    return toolbar


def setup_gui(window: QMainWindow) -> Dict[str, Any]:
    """Assemble all standard GUI components for *window*.

    Args:
        window: The QMainWindow to configure.

    Returns:
        Dict[str, Any]: Mapping of component names to instances::

            {
                "toolbar": QToolBar,
                "status_bar": QStatusBar,
                "main_frame": QWidget,
            }

    Example::

        components = setup_gui(window)
        components["status_bar"].showMessage("Loaded")
    """
    toolbar = create_toolbar(window)
    status_bar = create_status_bar(window)

    main_frame = QWidget()
    window.setCentralWidget(main_frame)

    logger.debug("GUI setup complete")
    return {
        "toolbar": toolbar,
        "status_bar": status_bar,
        "main_frame": main_frame,
    }
