"""
Menu creation helpers for PyQt6.

Provides create_menu() and setup_keyboard_shortcuts() used during the
M8→M9 migration.  Full menu construction lives in M9.

Example usage::

    from gui.menu import create_menu, setup_keyboard_shortcuts
    create_menu(window, callbacks)
    setup_keyboard_shortcuts(window, callbacks)
"""
import logging
from typing import Dict, Callable, Any

from PyQt6.QtWidgets import QMainWindow, QMenuBar, QMenu
from PyQt6.QtGui import QAction, QKeySequence

logger = logging.getLogger(__name__)


def create_menu(window: QMainWindow,
                callbacks: Dict[str, Callable]) -> QMenuBar:
    """Build the application menu bar and attach it to *window*.

    Args:
        window: The QMainWindow that owns the menu bar.
        callbacks: Mapping of action names to callables, e.g.::

            {
                "new": handler_new,
                "open": handler_open,
                "save": handler_save,
                "exit": handler_exit,
            }

    Returns:
        QMenuBar: The constructed menu bar.

    Example::

        menubar = create_menu(window, {"exit": app.quit})
    """
    menubar: QMenuBar = window.menuBar()

    # File menu
    file_menu: QMenu = menubar.addMenu("&File")
    for action_name, label, shortcut in [
        ("new", "&New", "Ctrl+N"),
        ("open", "&Open", "Ctrl+O"),
        ("save", "&Save", "Ctrl+S"),
        ("exit", "E&xit", "Ctrl+Q"),
    ]:
        act = QAction(label, window)
        act.setShortcut(QKeySequence(shortcut))
        if action_name in callbacks:
            act.triggered.connect(callbacks[action_name])
        file_menu.addAction(act)

    # Project menu
    project_menu: QMenu = menubar.addMenu("&Project")
    for action_name, label in [
        ("settings", "&Settings"),
        ("close_project", "&Close"),
    ]:
        act = QAction(label, window)
        if action_name in callbacks:
            act.triggered.connect(callbacks[action_name])
        project_menu.addAction(act)

    # Help menu
    help_menu: QMenu = menubar.addMenu("&Help")
    for action_name, label in [
        ("about", "&About"),
    ]:
        act = QAction(label, window)
        if action_name in callbacks:
            act.triggered.connect(callbacks[action_name])
        help_menu.addAction(act)

    logger.debug("Menu bar created")
    return menubar


def setup_keyboard_shortcuts(window: QMainWindow,
                              callbacks: Dict[str, Callable]) -> None:
    """Register global keyboard shortcuts on *window*.

    Args:
        window: The QMainWindow that owns the shortcuts.
        callbacks: Mapping of action names to callables (same format
            as in :func:`create_menu`).

    Example::

        setup_keyboard_shortcuts(window, {"save": handler_save})
    """
    shortcut_map = {
        "new": "Ctrl+N",
        "open": "Ctrl+O",
        "save": "Ctrl+S",
        "exit": "Ctrl+Q",
    }
    for action_name, key_seq in shortcut_map.items():
        if action_name in callbacks:
            act = QAction(window)
            act.setShortcut(QKeySequence(key_seq))
            act.triggered.connect(callbacks[action_name])
            window.addAction(act)
    logger.debug("Keyboard shortcuts registered")
