"""
High-level menu setup for the application object.

Provides setup_menu() which takes the application context and wires
the full menu bar.  Full implementation in M9.

Example usage::

    from gui.menu_setup import setup_menu
    setup_menu(app)
"""
import logging
from typing import Any

logger = logging.getLogger(__name__)


def setup_menu(app: Any) -> None:
    """Attach the application menu bar to *app.window*.

    Builds File / Preferences / Tools / Help menus.
    Full PyQt6 implementation is deferred to M9 (startup sequence).

    Args:
        app: Application context object.  Expected to expose a
            ``window`` attribute of type ``QMainWindow``.

    Example::

        setup_menu(app)
    """
    try:
        window = getattr(app, "window", None)
        if window is None:
            logger.warning(
                "setup_menu: app.window is None — menu not attached"
            )
            return

        from PyQt6.QtWidgets import QMenuBar, QMenu
        from PyQt6.QtGui import QAction

        menubar: QMenuBar = window.menuBar()

        # File menu
        file_menu: QMenu = menubar.addMenu("&File")
        for label, attr in [
            ("&Open…", "open_file"),
            ("&Save",  "save_file"),
            ("E&xit",  "quit"),
        ]:
            act = QAction(label, window)
            cb = getattr(app, attr, None)
            if cb:
                act.triggered.connect(cb)
            file_menu.addAction(act)

        # Preferences menu
        prefs_menu: QMenu = menubar.addMenu("&Preferences")
        act = QAction("&Preferences…", window)
        cb = getattr(app, "open_preferences", None)
        if cb:
            act.triggered.connect(cb)
        prefs_menu.addAction(act)

        # Tools menu
        tools_menu: QMenu = menubar.addMenu("&Tools")
        act = QAction("&Batch Operations…", window)
        cb = getattr(app, "open_batch_operations", None)
        if cb:
            act.triggered.connect(cb)
        tools_menu.addAction(act)

        # Help menu
        help_menu: QMenu = menubar.addMenu("&Help")
        act = QAction("&Help", window)
        act.triggered.connect(lambda: __import__("gui.help_window", fromlist=["show_help_window"]).show_help_window(window))
        help_menu.addAction(act)
        act_about = QAction("&About…", window)
        cb = getattr(app, "show_about", None)
        if cb:
            act_about.triggered.connect(cb)
        help_menu.addAction(act_about)

        logger.debug("setup_menu complete")

    except Exception:  # noqa: BLE001
        logger.warning(
            "setup_menu: Full implementation deferred to M9",
            exc_info=True,
        )
