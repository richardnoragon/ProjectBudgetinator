"""Validation rules base class and shared constants for ProjectBudgetinator.

Provides ``BaseRule`` as the abstract base for all validation rule classes,
and ``SUM_TOLERANCE`` as the authoritative floating-point comparison threshold
for sum-equality checks (§8.2).

Full implementation in M7 (services/db/validation restructure milestone).
Canonical import form:
    from src.validation.rules import BaseRule, SUM_TOLERANCE
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

SUM_TOLERANCE: float = 0.01
"""Maximum acceptable absolute difference when comparing two sum values (§8.2).

All sum-equality checks in the codebase must use this constant rather than a
hard-coded epsilon value.

Example::

    if abs(computed_total - expected_total) > SUM_TOLERANCE:
        raise ValidationError("Sum mismatch", error_code="ERR-0010")
"""


class BaseRule(ABC):
    """Abstract base class for all mask and validation rules.

    Subclasses implement ``apply()`` to perform a specific cell-level or
    sheet-level rule. Rules are authored in the companion ``_rules.py``
    module bundled with each template package.

    Full implementation in M7.

    Example::

        class MyRule(BaseRule):
            def apply(self, context):
                ...
    """

    @abstractmethod
    def apply(self, context: dict[str, Any]) -> list[str]:
        """Apply this rule to the given *context*.

        Args:
            context: Dict containing at minimum ``cell_ref`` and ``value`` keys.

        Returns:
            List of validation error strings. Empty list means the rule passed.

        Example::

            errors = rule.apply({"cell_ref": "B5", "value": 3.14})
            assert errors == []
        """
