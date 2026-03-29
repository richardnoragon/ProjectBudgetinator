"""Audit log repository placeholder for ProjectBudgetinator.

``AuditRepository`` stubs out the future audit-trail storage interface.
Every public method raises ``NotImplementedError`` directly — MySQL
integration is a Ph2+ deliverable (§5).

Canonical import form:
    from src.db.audit_repository import AuditRepository
"""

from __future__ import annotations

from typing import Any


class AuditRepository:
    """Ph1 stub for the audit-trail database repository.

    Every method raises ``NotImplementedError`` directly.
    This class will be implemented when MySQL integration is introduced at Ph2+.

    Example::

        # At Ph1 this will raise NotImplementedError:
        repo = AuditRepository()
        repo.log_action("user_login", username="alice")
    """

    def log_action(self, action: str, **context: Any) -> None:
        """Record an audit-trail action. Not implemented at Ph1.

        Args:
            action: Short action identifier (e.g. ``"user_login"``).
            **context: Additional contextual key-value pairs.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101

    def query_actions(
        self,
        username: str | None = None,
        action: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Query audit-trail records. Not implemented at Ph1.

        Args:
            username: Filter by username.
            action: Filter by action type.
            limit: Maximum number of records to return.

        Returns:
            List of audit record dicts.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101
