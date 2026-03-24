"""MaskEngine: Ph1 functional passthrough for cell-commit cascade rules.

The ``MaskEngine`` applies mask rules from the companion ``_rules.py`` module
on each cell commit. At Ph1 it is a **functional passthrough**: all methods are
fully typed, documented, and callable, but return empty/no-op results rather
than executing real cascade logic.

Ph2+ will replace the passthrough implementations with the real cascade engine.

Full typed passthrough implementation in M5 (core modules milestone).
Canonical import form:
    from src.core.mask_engine import MaskEngine
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


class MaskEngine:
    """Ph1 functional passthrough mask-rules engine.

    Stores the loaded rules object but does not execute cascade logic at Ph1.
    Every method is fully typed, documented, and callable. None raise
    ``NotImplementedError`` — the Ph1 contract is that these are deliberate
    no-ops, not missing implementations (§12).

    The ``Workbook`` class is the single coordinator for ``validate_consistency()``
    calls (§5.1); no other module calls this method directly.

    Full passthrough implementation in M5.

    Example::

        engine = MaskEngine(rules=None)
        cascades = engine.on_cell_commit("B5", 42.0)
        assert cascades == []
    """

    def __init__(self, rules: Any) -> None:
        """Initialise MaskEngine with a rules object.

        Stores *rules* for later use; does not execute any rule logic at init.

        Args:
            rules: The loaded rules module or object from ``_rules.py``.
                   May be ``None`` at Ph1.

        Example::

            engine = MaskEngine(rules=None)
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def on_cell_commit(self, cell_ref: str, new_value: Any) -> list[Any]:
        """Handle a cell-commit event from the table view.

        At Ph1: returns an empty list (no cascade actions).

        Args:
            cell_ref: Cell reference string (e.g. ``"B5"`` or ``"P1!C10"``).
            new_value: The newly committed cell value.

        Returns:
            Empty list at Ph1. Ph2+ returns list of cascade actions.

        Example::

            cascades = engine.on_cell_commit("B5", 3.14)
            assert cascades == []
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def validate_consistency(self) -> None:
        """Validate workbook-wide mask consistency. No-op at Ph1.

        Called exclusively via ``Workbook.validate_consistency()`` (§5.1).
        At Ph1: returns immediately without raising.

        Example::

            engine.validate_consistency()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def check_circular_dependencies(self) -> None:
        """Check mask rules for circular dependency chains. No-op at Ph1.

        Example::

            engine.check_circular_dependencies()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def check_cascade_depth(self, limit: int) -> None:
        """Validate that no cascade chain exceeds *limit* hops. No-op at Ph1.

        Args:
            limit: Maximum allowed cascade depth (default from
                   ``DEFAULTS["cascade_depth_limit"]`` = 5).

        Example::

            engine.check_cascade_depth(5)
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def write_formulas_on_save(self, workbook: Any) -> None:
        """Write computed formula strings into the workbook before saving. No-op at Ph1.

        Args:
            workbook: The openpyxl ``Workbook`` object being saved.

        Example::

            engine.write_formulas_on_save(wb)
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub
