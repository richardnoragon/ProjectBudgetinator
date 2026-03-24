"""Database schema management placeholder for ProjectBudgetinator.

``Schema`` stubs out the future database schema migration interface.
Every public method raises ``NotImplementedError`` directly — MySQL
integration is a Ph2+ deliverable (§5).

Canonical import form:
    from src.db.schema import Schema
"""

from __future__ import annotations


class Schema:
    """Ph1 stub for database schema management.

    Every method raises ``NotImplementedError`` directly.
    This class will be implemented when MySQL integration is introduced at Ph2+.

    Example::

        # At Ph1 this will raise NotImplementedError:
        schema = Schema()
        schema.migrate(target_version=2)
    """

    def migrate(self, target_version: int) -> None:
        """Run schema migrations up to *target_version*. Not implemented at Ph1.

        Args:
            target_version: The target schema version number.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101

    def current_version(self) -> int:
        """Return the current schema version. Not implemented at Ph1.

        Returns:
            Schema version integer.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101

    def validate(self) -> bool:
        """Validate current schema consistency. Not implemented at Ph1.

        Returns:
            True if schema is consistent.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101
