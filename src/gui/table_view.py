"""TableView: PyQt6 editable data table widget with mask-engine integration.

Wraps ``QTableWidget`` with column-type-aware rendering, in-cell editing (§9),
recent-change gradient highlighting (§9), and ``MaskEngine`` cell-commit
integration (§5.1 / §9 / M10.2 / M10.7).

Canonical import form::

    from src.gui.table_view import TableView
"""

from __future__ import annotations

import logging
from typing import Any, Optional

try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QColor, QKeyEvent
    from PyQt6.QtWidgets import (
        QAbstractItemView,
        QTableWidget,
        QTableWidgetItem,
    )
    _PYQT6_AVAILABLE = True
except ImportError:
    _PYQT6_AVAILABLE = False  # type: ignore[assignment]

_log = logging.getLogger(__name__)

# Recent-change gradient colours (most recent → oldest visible).
# Depth is configurable; these are the default three-level palette.
_CHANGE_COLOURS = [
    QColor(255, 255, 153) if _PYQT6_AVAILABLE else None,   # most recent — yellow
    QColor(255, 230, 180) if _PYQT6_AVAILABLE else None,   # one prior — pale orange
    QColor(230, 245, 255) if _PYQT6_AVAILABLE else None,   # two prior — pale blue
]


if _PYQT6_AVAILABLE:
    class TableView(QTableWidget):  # type: ignore[misc]
        """Editable budget data table with mask-engine and gradient highlight support.

        Features:
        - In-cell editing on double-click or F2; Escape cancels without firing mask.
        - ``MaskEngine.on_cell_commit()`` fired on Tab / Enter / arrow keys / mouse
          click-within-app, routed through ``Workbook.validate_consistency()`` (§5.1).
        - Recent-change gradient highlighting — depth from ``change_highlight.depth``
          config key (default 3); most-recent = full intensity, each prior fades.
        - Column headers and types loaded from a ``Template`` instance.

        Example::

            table = TableView(rows=20, columns=8, parent=main_window)
            table.load_template(template)
        """

        def __init__(
            self,
            rows: int = 0,
            columns: int = 0,
            parent: Optional[Any] = None,
        ) -> None:
            """Initialise the TableView.

            Args:
                rows: Initial number of rows.
                columns: Initial number of columns.
                parent: Optional parent widget.
            """
            super().__init__(rows, columns, parent)
            self._workbook: Optional[Any] = None
            self._change_history: list[tuple[int, int]] = []  # (row, col) most-recent first
            self._highlight_depth: int = 3
            self._edit_cancelled: bool = False

            self.setEditTriggers(
                QAbstractItemView.EditTrigger.DoubleClicked
                | QAbstractItemView.EditTrigger.EditKeyPressed
            )
            self.cellChanged.connect(self._on_cell_changed)

        # ------------------------------------------------------------------
        # Public API
        # ------------------------------------------------------------------

        def load_template(self, template: Any) -> None:
            """Apply a ``Template`` instance to configure column headers and types.

            Reads ``template.sheet_names`` and ``template.column_headers()`` and
            builds the table header row.  The active sheet is the first non-metadata
            sheet.

            Args:
                template: A ``src.core.template.Template`` instance.

            Example::

                table.load_template(template)
            """
            sheets = [s for s in template.sheet_names if not s.startswith("_")]
            if not sheets:
                _log.warning("TableView.load_template: no usable sheets in template")
                return

            active_sheet = sheets[0]
            headers = template.column_headers(active_sheet)
            self.setColumnCount(len(headers))
            self.setHorizontalHeaderLabels(headers)
            _log.info(
                "TableView.load_template: loaded %d columns from sheet %r",
                len(headers),
                active_sheet,
            )

        def set_workbook(self, workbook: Any) -> None:
            """Register the open Workbook instance for mask-engine callbacks.

            Args:
                workbook: A ``src.core.workbook.Workbook`` instance.

            Example::

                table.set_workbook(workbook)
            """
            self._workbook = workbook

        def set_highlight_depth(self, depth: int) -> None:
            """Set the number of historical cell changes to highlight.

            Args:
                depth: Number of recently-changed cells to colour-highlight.
                       Minimum 0 (highlights disabled); maximum capped at 10.

            Example::

                table.set_highlight_depth(3)
            """
            self._highlight_depth = max(0, min(depth, 10))

        # ------------------------------------------------------------------
        # Keyboard + editing overrides
        # ------------------------------------------------------------------

        def keyPressEvent(self, event: QKeyEvent) -> None:
            """Handle key presses — Escape cancels edit; others commit.

            Escape cancels the current in-progress edit without firing the mask
            engine (§9).  All other keys delegate to the default handler, which
            commits the value and fires ``_on_cell_changed`` via ``cellChanged``.

            Args:
                event: The key press event.

            Example::

                # (called automatically by Qt event loop)
            """
            if event.key() == Qt.Key.Key_Escape and self.state() == QAbstractItemView.State.EditingState:
                self._edit_cancelled = True
                self.closePersistentEditor(self.currentItem())
                event.accept()
                return
            self._edit_cancelled = False
            super().keyPressEvent(event)

        # ------------------------------------------------------------------
        # Internal cell-commit handler
        # ------------------------------------------------------------------

        def _on_cell_changed(self, row: int, col: int) -> None:
            """Respond to a cell-value change (fired by ``cellChanged`` signal).

            If the change was triggered by an Escape-cancelled edit, do nothing.
            Otherwise:
            1. Record the (row, col) in the change history.
            2. Re-apply gradient highlighting.
            3. Invoke ``Workbook.validate_consistency()`` via the single-coordinator
               contract (§5.1).

            Args:
                row: Changed cell row index.
                col: Changed cell column index.

            Example::

                # (called automatically via cellChanged signal)
            """
            if self._edit_cancelled:
                self._edit_cancelled = False
                return

            # Record change for gradient highlight.
            pos = (row, col)
            if pos in self._change_history:
                self._change_history.remove(pos)
            self._change_history.insert(0, pos)

            self._apply_highlights()

            # Invoke mask engine via workbook coordinator (§5.1).
            if self._workbook is not None:
                item = self.item(row, col)
                new_value = item.text() if item else ""
                col_header = (
                    self.horizontalHeaderItem(col).text()
                    if self.horizontalHeaderItem(col)
                    else str(col)
                )
                cell_ref = f"{col_header}{row + 1}"
                try:
                    if hasattr(self._workbook, "_mask_engine") and self._workbook._mask_engine is not None:
                        self._workbook._mask_engine.on_cell_commit(cell_ref, new_value)
                    self._workbook.validate_consistency()
                except Exception as exc:  # noqa: BLE001
                    _log.warning("TableView: mask engine error on cell commit: %s", exc)

        def _apply_highlights(self) -> None:
            """Re-colour the most-recently-changed cells with the gradient palette.

            Iterates over ``_change_history[:_highlight_depth]`` and applies
            decreasing-intensity background colours.  Cells beyond the depth
            receive no special background.

            Example::

                self._apply_highlights()
            """
            # Clear backgrounds on the previously highlighted + one extra slot.
            for row, col in self._change_history[: self._highlight_depth + 1]:
                item = self.item(row, col)
                if item:
                    item.setBackground(QColor(255, 255, 255))

            # Apply gradient to the current history window.
            for idx, (row, col) in enumerate(
                self._change_history[: self._highlight_depth]
            ):
                colour = (
                    _CHANGE_COLOURS[idx]
                    if idx < len(_CHANGE_COLOURS)
                    else _CHANGE_COLOURS[-1]
                )
                item = self.item(row, col)
                if item and colour is not None:
                    item.setBackground(colour)

else:
    class TableView:  # type: ignore[no-redef]
        """Stub TableView when PyQt6 is not importable."""

        def __init__(
            self,
            rows: int = 0,
            columns: int = 0,
            parent: Optional[Any] = None,
        ) -> None:
            """Stub init."""
            raise ImportError("PyQt6 is required to run TableView.")

