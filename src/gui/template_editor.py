"""TemplateEditor: PyQt6 dialog for creating and editing workbook templates.

Allows column/header definition, data type assignment, template save and
template replacement operations. Full implementation in M10.

Canonical import form:
    from src.gui.template_editor import TemplateEditor
"""

from __future__ import annotations

try:
    from PyQt6.QtWidgets import QDialog
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]


if _PYQT6_AVAILABLE:
    class TemplateEditor(QDialog):  # type: ignore[misc]
        """Modal dialog for template creation and management.

        Provides a UI for:
        - Column/header definition (add, edit, remove columns).
        - Data type assignment per column (string/number/date/boolean, §8.1).
        - Saving a new template as ``template_YYYY-MM-DD.xlsx`` + ``_rules.py``.
        - Template replacement with lock-file guard and archive step.

        At M2 this is a structural stub. Full implementation in M10.

        Example::

            editor = TemplateEditor(parent=main_window)
            if editor.exec() == QDialog.DialogCode.Accepted:
                new_template = editor.get_template()
        """

        def __init__(self, parent: object = None) -> None:
            """Initialise the TemplateEditor stub.

            Args:
                parent: Optional parent widget.
            """
            super().__init__(parent)  # type: ignore[call-arg]
            self.setWindowTitle("Template Editor")
else:
    class TemplateEditor:  # type: ignore[no-redef]
        """Stub TemplateEditor when PyQt6 is not importable."""

        def __init__(self, parent: object = None) -> None:
            """Initialise stub TemplateEditor."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")
