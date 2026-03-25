"""Helper script to write M8 PyQt6-migrated GUI files."""
import pathlib

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"

files = {}

# ─────────────────────────────────────────────────────────────────────────────
files["gui/window.py"] = '''\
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
'''

# ─────────────────────────────────────────────────────────────────────────────
files["gui/menu.py"] = '''\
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
'''

# ─────────────────────────────────────────────────────────────────────────────
files["gui/menu_setup.py"] = '''\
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
        act = QAction("&About…", window)
        cb = getattr(app, "show_about", None)
        if cb:
            act.triggered.connect(cb)
        help_menu.addAction(act)

        logger.debug("setup_menu complete")

    except Exception:  # noqa: BLE001
        logger.warning(
            "setup_menu: Full implementation deferred to M9",
            exc_info=True,
        )
'''

# ─────────────────────────────────────────────────────────────────────────────
files["gui/dialogs.py"] = '''\
"""
Dialog boxes and forms for user input.

Provides :class:`ProjectSettingsDialog` and :class:`AboutDialog`
as PyQt6 QDialog subclasses plus re-exports from :mod:`.progress_dialog`.

Example usage::

    from gui.dialogs import ProjectSettingsDialog
    dlg = ProjectSettingsDialog(parent)
    if dlg.exec():
        settings = dlg.result
"""
import logging
from typing import Dict, Any, Optional

from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QLabel,
    QLineEdit, QVBoxLayout, QPushButton, QWidget,
)
from PyQt6.QtCore import Qt

from .progress_dialog import (
    ProgressDialog, ProgressContext, ThreadedProgressOperation,
    show_progress_for_operation, create_progress_dialog,
)

logger = logging.getLogger(__name__)

__all__ = [
    "ProjectSettingsDialog",
    "AboutDialog",
    "ProgressDialog",
    "ProgressContext",
    "ThreadedProgressOperation",
    "show_progress_for_operation",
    "create_progress_dialog",
]


class ProjectSettingsDialog(QDialog):
    """Dialog for entering project settings.

    Args:
        parent: Parent widget.

    Attributes:
        result: ``{"title": str}`` on acceptance, ``None`` if cancelled.

    Example::

        dlg = ProjectSettingsDialog(parent)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            print(dlg.result["title"])
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Project Settings")
        self.setFixedSize(400, 120)
        self.result: Optional[Dict[str, Any]] = None

        layout = QFormLayout(self)

        self._title_edit = QLineEdit()
        layout.addRow("Project Title:", self._title_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self._on_cancel)
        layout.addRow(buttons)

    def _on_ok(self) -> None:
        """Accept the dialog and store result."""
        self.result = {"title": self._title_edit.text()}
        self.accept()

    def _on_cancel(self) -> None:
        """Reject the dialog and clear result."""
        self.result = None
        self.reject()


class AboutDialog(QDialog):
    """Dialog showing application information.

    Args:
        parent: Parent widget.
        version: Application version string.

    Example::

        dlg = AboutDialog(parent, "1.0.0")
        dlg.exec()
    """

    def __init__(self, parent: Optional[QWidget] = None,
                 version: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle("About Project Budgetinator")
        self.setFixedSize(320, 180)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_lbl = QLabel("Project Budgetinator")
        font = title_lbl.font()
        font.setPointSize(14)
        font.setBold(True)
        title_lbl.setFont(font)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_lbl)

        version_lbl = QLabel(f"Version {version}")
        version_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_lbl)

        copy_lbl = QLabel("\u00a9 2024 Your Name")
        copy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copy_lbl.setStyleSheet("font-size: 8pt;")
        layout.addWidget(copy_lbl)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setFixedWidth(80)
        layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)
'''

# ─────────────────────────────────────────────────────────────────────────────
def write(rel: str, content: str) -> None:
    path = SRC / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")


print("Writing M8.6 small GUI files…")
for rel, content in files.items():
    write(rel, content)
print("Done.")
