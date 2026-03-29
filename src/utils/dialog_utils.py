"""Dialog utilities for creating and managing dialog boxes.

Provides simple convenience wrappers around PyQt6 :class:`QMessageBox` and
:class:`QInputDialog` so that callsite code stays terse.  Mirrors the
original Tkinter-era API (same function names and signatures) so that no
callsite changes are required.

Example::

    from utils.dialog_utils import show_error, confirm_action
    if confirm_action("Delete", "Delete this partner?"):
        do_delete()
"""

from __future__ import annotations

try:
    from PyQt6.QtWidgets import QMessageBox, QInputDialog, QWidget
    _PYQT6_AVAILABLE = True
except ImportError:  # pragma: no cover — CI without display
    _PYQT6_AVAILABLE = False


def _parent_widget(parent: object | None) -> "QWidget | None":
    """Return *parent* if it is a :class:`QWidget`, else ``None``."""
    if _PYQT6_AVAILABLE and isinstance(parent, QWidget):
        return parent  # type: ignore[return-value]
    return None


def confirm_action(title: str, message: str, parent: object = None) -> bool:
    """Show a Yes/No confirmation dialog.

    Args:
        title: Dialog window title.
        message: Confirmation question shown to the user.
        parent: Optional parent widget.

    Returns:
        ``True`` if the user chose **Yes**, ``False`` otherwise.

    Example::

        if confirm_action("Delete partner", "Really delete P3?"):
            workbook.remove_partner(3)
    """
    if not _PYQT6_AVAILABLE:
        return False
    reply = QMessageBox.question(
        _parent_widget(parent),
        title,
        message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    return reply == QMessageBox.StandardButton.Yes


def show_error(title: str, message: str, parent: object = None) -> None:
    """Show a modal error dialog.

    Args:
        title: Dialog window title.
        message: Error text shown to the user.
        parent: Optional parent widget.

    Example::

        show_error("Save Failed", "Could not write to disk.")
    """
    if not _PYQT6_AVAILABLE:
        import sys
        print(f"ERROR — {title}: {message}", file=sys.stderr)
        return
    QMessageBox.critical(_parent_widget(parent), title, message)


def show_info(title: str, message: str, parent: object = None) -> None:
    """Show a modal informational dialog.

    Args:
        title: Dialog window title.
        message: Information text shown to the user.
        parent: Optional parent widget.

    Example::

        show_info("Backup complete", "Backup saved to /backups/2025-01-01.xlsx")
    """
    if not _PYQT6_AVAILABLE:
        print(f"INFO — {title}: {message}")
        return
    QMessageBox.information(_parent_widget(parent), title, message)


def show_warning(title: str, message: str, parent: object = None) -> None:
    """Show a modal warning dialog.

    Args:
        title: Dialog window title.
        message: Warning text shown to the user.
        parent: Optional parent widget.

    Example::

        show_warning("Stale lock", "A lock file was found and removed.")
    """
    if not _PYQT6_AVAILABLE:
        import sys
        print(f"WARNING — {title}: {message}", file=sys.stderr)
        return
    QMessageBox.warning(_parent_widget(parent), title, message)


def get_input(
    title: str,
    prompt: str,
    initial_value: str = "",
    parent: object = None,
) -> str | None:
    """Show a single-line text-input dialog.

    Args:
        title: Dialog window title.
        prompt: Prompt label shown above the input field.
        initial_value: Pre-filled value in the input field.
        parent: Optional parent widget.

    Returns:
        The string entered by the user, or ``None`` if the dialog was
        cancelled.

    Example::

        name = get_input("Rename workpackage", "New name:", "WP1")
    """
    if not _PYQT6_AVAILABLE:
        return None
    text, ok = QInputDialog.getText(
        _parent_widget(parent),
        title,
        prompt,
        text=initial_value,
    )
    return text if ok else None
