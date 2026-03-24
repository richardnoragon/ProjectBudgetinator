"""TableView: PyQt6 table widget for displaying and editing budget data.

Wraps QTableWidget with column-type-aware rendering, mask-aware cell
colouring, and delegated validation on cell commit. Full implementation
in M10.

Canonical import form:
    from src.gui.table_view import TableView
"""

from __future__ import annotations

try:
    from PyQt6.QtWidgets import QTableWidget
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]


if _PYQT6_AVAILABLE:
    class TableView(QTableWidget):  # type: ignore[misc]
        """Budget data table view with mask-aware rendering.

        Wraps QTableWidget with:
        - Column type colouring (string/numeric/date/boolean, §8.1).
        - MaskEngine awareness: read-only cells shown in grey.
        - Inline validation delegate that fires on cell commit (M5 forward).
        - Row/column header sync with loaded ``Template`` instance.

        At M2 this is a structural stub. Full implementation in M10.

        Example::

            table = TableView(rows=20, columns=8, parent=main_window)
            table.load_template(template)
        """

        def __init__(self, rows: int = 0, columns: int = 0, parent: object = None) -> None:
            """Initialise the TableView stub.

            Args:
                rows: Initial number of rows.
                columns: Initial number of columns.
                parent: Optional parent widget.
            """
            super().__init__(rows, columns, parent)  # type: ignore[call-arg]

        def load_template(self, template: object) -> None:  # noqa: EM101
            """Apply a ``Template`` instance to configure column headers and types.

            Args:
                template: A ``src.core.template.Template`` instance.

            Raises:
                NotImplementedError: Implemented in M10.
            """
            raise NotImplementedError("Implemented in M10")  # noqa: EM101

else:
    class TableView:  # type: ignore[no-redef]
        """Stub TableView when PyQt6 is not importable."""

        def __init__(self, rows: int = 0, columns: int = 0, parent: object = None) -> None:
            """Initialise stub TableView."""
            raise ImportError("PyQt6 is required to run ProjectBudgetinator.")
