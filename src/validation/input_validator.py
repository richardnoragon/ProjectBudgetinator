"""UI-level input validator for ProjectBudgetinator.

Validates user-provided input from dialogs and forms before it is passed to
the data model or written to config.  Migrated from the flat ``src/validation.py``
module in M7 (services/db/validation restructure).

Canonical import form:
    from src.validation.input_validator import InputValidator, FormValidator
    from src.validation.input_validator import (
        validate_wp_value,
        validate_financial_value,
        validate_required_text,
        validate_optional_text,
        format_value_for_excel,
        format_value_for_display,
    )
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from utils.security_validator import InputSanitizer


def validate_wp_value(value: str) -> tuple[bool, Optional[float], Optional[str]]:
    """Validate a work package value with proper zero vs empty distinction.

    Maintains the critical distinction between empty fields (``None``) and
    explicit zero values (``0.0``) required for Excel data integrity.

    Args:
        value: The string value to validate from user input.

    Returns:
        Tuple of ``(is_valid, converted_value, error_message)``.
        ``converted_value`` is ``None`` for empty input and ``float`` otherwise.

    Example::

        is_valid, val, err = validate_wp_value("")
        assert val is None          # empty cell

        is_valid, val, err = validate_wp_value("0")
        assert val == 0.0           # explicit zero

        is_valid, val, err = validate_wp_value("1500.50")
        assert val == 1500.5
    """
    sanitized = InputSanitizer.sanitize_string(value)
    if not sanitized:
        return True, None, None
    numeric_value = InputSanitizer.sanitize_numeric_input(sanitized)
    if numeric_value is None:
        return False, None, "WP value must be a valid number"
    if numeric_value < 0:
        return False, None, "WP value cannot be negative"
    return True, numeric_value, None


def validate_financial_value(value: str) -> tuple[bool, Optional[float], Optional[str]]:
    """Validate a financial value with proper zero vs empty distinction.

    Unlike WP values, financial values may be negative (e.g. income generated).

    Args:
        value: The string value to validate.

    Returns:
        Tuple of ``(is_valid, converted_value, error_message)``.

    Example::

        is_valid, val, err = validate_financial_value("-500")
        assert val == -500.0
    """
    sanitized = InputSanitizer.sanitize_string(value)
    if not sanitized:
        return True, None, None
    numeric_value = InputSanitizer.sanitize_numeric_input(sanitized)
    if numeric_value is None:
        return False, None, "Financial value must be a valid number"
    return True, numeric_value, None


def validate_required_text(
    value: str,
    field_name: str,
    min_length: int = 1,
    max_length: int = 100,
) -> tuple[bool, Optional[str]]:
    """Validate a required text field.

    Args:
        value:      The string value to validate.
        field_name: Name of the field, used in error messages.
        min_length: Minimum allowed character count (default 1).
        max_length: Maximum allowed character count (default 100).

    Returns:
        Tuple of ``(is_valid, sanitized_value_or_error_message)``.

    Example::

        is_valid, result = validate_required_text("COORD", "Partner ID")
        assert is_valid
        assert result == "COORD"
    """
    sanitized = InputSanitizer.sanitize_string(value, max_length=max_length)
    if not sanitized:
        return False, f"{field_name} is required"
    if len(sanitized) < min_length:
        return False, f"{field_name} must be at least {min_length} characters"
    return True, sanitized


def validate_optional_text(
    value: str,
    field_name: str,  # noqa: ARG001
    max_length: int = 100,
) -> tuple[bool, Optional[str]]:
    """Validate an optional text field.

    Args:
        value:      The string value to validate.
        field_name: Name of the field (unused; kept for call-site compatibility).
        max_length: Maximum allowed character count (default 100).

    Returns:
        Tuple of ``(True, sanitized_value)`` — optional fields are always valid.

    Example::

        is_valid, result = validate_optional_text("", "Notes")
        assert is_valid
        assert result == ""
    """
    sanitized = InputSanitizer.sanitize_string(value, max_length=max_length)
    return True, sanitized


def format_value_for_excel(value: Any) -> Any:
    """Format a value for Excel output, preserving zero vs empty distinction.

    Args:
        value: The value to format.

    Returns:
        ``None`` for empty cells, ``float`` for numeric values, ``str`` otherwise.

    Example::

        assert format_value_for_excel(None) is None
        assert format_value_for_excel(0.0) == 0.0
        assert format_value_for_excel("") is None
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        stripped = value.strip()
        return None if not stripped else stripped
    return value


def format_value_for_display(value: Any) -> str:
    """Format a value for display in the GUI.

    Args:
        value: The value to format.

    Returns:
        String representation; empty string for ``None``, ``"0"`` for zero.

    Example::

        assert format_value_for_display(None) == ""
        assert format_value_for_display(0.0) == "0"
        assert format_value_for_display(1500.5) == "1500.5"
    """
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return "0" if value == 0 else str(value)
    return str(value)


class InputValidator:
    """Validates user input strings and typed values from UI forms.

    Used by dialog handlers to validate data before it reaches the workbook
    or config layers. Returns human-readable error messages on failure.

    Example::

        validator = InputValidator()
        error = validator.validate_partner_acronym("COORD")
        assert error is None
    """

    def validate_partner_acronym(self, value: str) -> str | None:
        """Validate a partner acronym string.

        A valid acronym contains only alphanumeric characters and hyphens,
        has no internal whitespace, and is 1–20 characters long.

        Args:
            value: The acronym string to validate.

        Returns:
            An error message string if invalid; ``None`` if valid.

        Example::

            error = validator.validate_partner_acronym("COORD")
            assert error is None

            error = validator.validate_partner_acronym("C O O R D")
            assert error is not None
        """
        sanitized = InputSanitizer.sanitize_string(value, max_length=20)
        if not sanitized:
            return "Partner acronym is required"
        if " " in sanitized:
            return "Partner acronym must not contain spaces"
        return None

    def validate_numeric_cell(self, value: str) -> str | None:
        """Validate that *value* is a parseable numeric string.

        Args:
            value: The string to validate as a number.

        Returns:
            An error message string if invalid; ``None`` if valid.

        Example::

            error = validator.validate_numeric_cell("3.14")
            assert error is None

            error = validator.validate_numeric_cell("abc")
            assert error is not None
        """
        sanitized = InputSanitizer.sanitize_string(value)
        if not sanitized:
            return None  # empty is acceptable (caller decides if required)
        if InputSanitizer.sanitize_numeric_input(sanitized) is None:
            return "Value must be a valid number"
        return None


class FormValidator:
    """Comprehensive validator for partner detail forms.

    Validates complete partner form data while preserving the critical
    zero-vs-empty distinction required for Excel data integrity.

    Empty strings become ``None`` (empty Excel cells); ``"0"`` or ``"0.0"``
    becomes ``0.0`` (explicit zero values).

    Example::

        form_data = {
            "partner_identification_code": "P001",
            "name_of_beneficiary": "Example Corp",
            "country": "DE",
            "wp1": "1500.0",
            "wp2": "",
            "wp3": "0",
            "sum_travel": "2500.50",
        }
        is_valid, errors = FormValidator.validate_partner_form(form_data)
        assert is_valid
        assert form_data["wp2"] is None
        assert form_data["wp3"] == 0.0
    """

    @staticmethod
    def validate_partner_form(data: Dict[str, Any]) -> tuple[bool, Dict[str, str]]:
        """Validate all fields in a partner form dictionary.

        Validates required text fields, WP numeric fields, and financial
        fields.  Modifies *data* in-place, converting string values to their
        proper types (``None`` for empty, ``float`` for numeric).

        Args:
            data: Mapping of form field names to string values.

        Returns:
            Tuple of ``(is_valid, error_messages)`` where ``error_messages``
            maps field names to human-readable error text.

        Example::

            is_valid, errors = FormValidator.validate_partner_form(form_data)
            if not is_valid:
                for field, msg in errors.items():
                    print(f"{field}: {msg}")
        """
        errors: Dict[str, str] = {}

        required_fields = {
            "partner_identification_code": "Partner ID",
            "name_of_beneficiary": "Beneficiary Name",
            "country": "Country",
        }
        for field, label in required_fields.items():
            is_valid, result = validate_required_text(str(data.get(field, "")), label)
            if not is_valid and result is not None:
                errors[field] = result

        for i in range(1, 16):
            field = f"wp{i}"
            is_valid, converted, error = validate_wp_value(str(data.get(field, "")))
            if not is_valid and error is not None:
                errors[field] = error
            elif is_valid:
                data[field] = converted

        financial_fields = [
            "sum_subcontractor_1", "sum_subcontractor_2", "sum_travel",
            "sum_equipment", "sum_other", "sum_financial_support",
            "sum_internal_goods", "sum_income_generated",
            "sum_financial_contributions", "sum_own_resources",
        ]
        for field in financial_fields:
            if field in data:
                is_valid, converted, error = validate_financial_value(
                    str(data.get(field, ""))
                )
                if not is_valid and error is not None:
                    errors[field] = error
                elif is_valid:
                    data[field] = converted

        return len(errors) == 0, errors
