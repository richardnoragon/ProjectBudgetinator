"""src.validation package — canonical input and schema validation.

Migrated from the flat ``src/validation.py`` module in M7.  All call sites
that previously imported from ``validation`` (the flat module) now resolve
to this package via the same bare import name.

Provides:
- ``SchemaValidator``: JSON Schema validation for partner/WP records.
- ``InputValidator``: UI-level input validation rules.
- ``FormValidator``: Comprehensive partner-form validator (zero-vs-empty-safe).
- ``BaseRule`` and ``SUM_TOLERANCE``: base rule class and sum-tolerance constant.
- Module-level helpers: ``validate_wp_value``, ``validate_financial_value``,
  ``validate_required_text``, ``validate_optional_text``,
  ``format_value_for_excel``, ``format_value_for_display``.

Canonical import forms:
    from src.validation.schema_validator import SchemaValidator
    from src.validation.input_validator import InputValidator, FormValidator
    from src.validation.rules import BaseRule, SUM_TOLERANCE
    from src.validation import FormValidator  # backwards-compat shortcut
"""

from .input_validator import (
    FormValidator,
    InputValidator,
    format_value_for_display,
    format_value_for_excel,
    validate_financial_value,
    validate_optional_text,
    validate_required_text,
    validate_wp_value,
)
from .rules import BaseRule, SUM_TOLERANCE
from .schema_validator import SchemaValidator

__all__ = [
    "FormValidator",
    "InputValidator",
    "SchemaValidator",
    "BaseRule",
    "SUM_TOLERANCE",
    "validate_wp_value",
    "validate_financial_value",
    "validate_required_text",
    "validate_optional_text",
    "format_value_for_excel",
    "format_value_for_display",
]
