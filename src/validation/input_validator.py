"""UI-level input validator for ProjectBudgetinator.

Validates user-provided input from dialogs and forms before it is passed to
the data model or written to config.

Full implementation in M7 (services/db/validation restructure milestone).
Canonical import form:
    from src.validation.input_validator import InputValidator
"""

from __future__ import annotations


class InputValidator:
    """Validates user input strings and typed values from UI forms.

    Used by dialog handlers to validate data before it reaches the workbook
    or config layers. Returns human-readable error messages on failure.

    Full implementation in M7.

    Example::

        validator = InputValidator()
        error = validator.validate_partner_acronym("C O O R D")
        if error:
            show_error(error)
    """

    def validate_partner_acronym(self, value: str) -> str | None:
        """Validate a partner acronym string.

        Args:
            value: The acronym string to validate.

        Returns:
            An error message string if invalid; ``None`` if valid.

        Example::

            error = validator.validate_partner_acronym("COORD")
            assert error is None
        """
        raise NotImplementedError("Implemented in M7")  # noqa: EM101 — placeholder stub

    def validate_numeric_cell(self, value: str) -> str | None:
        """Validate that *value* is a parseable numeric string.

        Args:
            value: The string to validate as a number.

        Returns:
            An error message string if invalid; ``None`` if valid.

        Example::

            error = validator.validate_numeric_cell("3.14")
            assert error is None
        """
        raise NotImplementedError("Implemented in M7")  # noqa: EM101 — placeholder stub
