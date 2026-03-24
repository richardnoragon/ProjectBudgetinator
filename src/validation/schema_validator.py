"""JSON Schema validator for partner and work-package records.

Validates incoming partner and work-package dicts against the normative
JSON Schema defined in ``docs/specs/partner_wp_schema.json`` (§2.3).

Full implementation in M7 (services/db/validation restructure milestone).
Canonical import form:
    from src.validation.schema_validator import SchemaValidator
"""

from __future__ import annotations

from typing import Any


class SchemaValidator:
    """Validates partner and work-package records against the §2.3 JSON Schema.

    Load the normative schema from ``docs/specs/partner_wp_schema.json`` and
    use ``validate_partner()`` / ``validate_work_package()`` to validate records
    before persisting them.

    Full implementation in M7.

    Example::

        validator = SchemaValidator()
        errors = validator.validate_partner({"partner_id": "P1", "acronym": "COORD"})
    """

    def validate_partner(self, record: dict[str, Any]) -> list[str]:
        """Validate a partner record against ``partner_wp_schema.json``.

        Args:
            record: Partner record dict to validate.

        Returns:
            List of validation error strings. Empty list means valid.

        Example::

            errors = validator.validate_partner({"partner_id": "P1", "acronym": "COORD"})
            assert errors == []
        """
        raise NotImplementedError("Implemented in M7")  # noqa: EM101 — placeholder stub

    def validate_work_package(self, record: dict[str, Any]) -> list[str]:
        """Validate a work-package record against ``partner_wp_schema.json``.

        Args:
            record: Work-package record dict to validate.

        Returns:
            List of validation error strings. Empty list means valid.

        Example::

            errors = validator.validate_work_package({"wp_id": "WP1", "name": "Management"})
            assert errors == []
        """
        raise NotImplementedError("Implemented in M7")  # noqa: EM101 — placeholder stub
