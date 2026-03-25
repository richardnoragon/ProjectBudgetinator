"""Core functionality for managing project information.

Provides utilities for creating and initialising project folder structures.
Tkinter message-boxes replaced with PyQt6 :class:`QMessageBox` in M8.

Example::

    from core.project import create_project_folder
    if create_project_folder("/data/projects/HORIZON"):
        print("Folder created.")
"""

from __future__ import annotations

import os

try:
    from PyQt6.QtWidgets import QMessageBox
    _PYQT6_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PYQT6_AVAILABLE = False


def create_project_folder(project_dir: str) -> bool:
    """Create a project folder structure at *project_dir*.

    Args:
        project_dir: Absolute path to the target project directory.

    Returns:
        ``True`` if the directory was created or already exists;
        ``False`` on error.

    Example::

        success = create_project_folder("/data/projects/HORIZON")
    """
    if not os.path.exists(project_dir):
        try:
            os.makedirs(project_dir)
            return True
        except Exception as exc:
            if _PYQT6_AVAILABLE:
                QMessageBox.critical(None, "Error", f"Failed to create project folder: {exc}")
            else:
                import sys
                print(f"ERROR: Failed to create project folder: {exc}", file=sys.stderr)
            return False
    return True


def initialize_project(workbook: object, project_info: dict) -> None:
    """Initialise a new project in *workbook*.

    .. note::
        Full implementation deferred to M10 (PyQt6 Template Editor + File
        Open).  This function is a Ph1 passthrough no-op.

    Args:
        workbook: The currently opened :class:`core.workbook.Workbook`.
        project_info: Dictionary of project metadata.

    Example::

        initialize_project(wb, {"name": "HORIZON", "start": "2025-01-01"})
    """
    # Ph1 passthrough — implementation in M10.
