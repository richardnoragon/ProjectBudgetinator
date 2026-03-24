"""Database connection placeholder for ProjectBudgetinator.

``Connection`` stubs out the future MySQL connection interface.
Every public method raises ``NotImplementedError`` directly — MySQL
integration is a Ph2+ deliverable (§5).

Canonical import form:
    from src.db.connection import Connection
"""

from __future__ import annotations


class Connection:
    """Ph1 stub for the MySQL database connection.

    Every method raises ``NotImplementedError`` directly.
    This class will be implemented when MySQL integration is introduced at Ph2+.

    Example::

        # At Ph1 this will raise NotImplementedError:
        conn = Connection()
        conn.connect("localhost", 3306, "budgetinator_db")
    """

    def connect(self, host: str, port: int, database: str) -> None:
        """Open a database connection. Not implemented at Ph1.

        Args:
            host: Database hostname.
            port: Database port number.
            database: Database name.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101

    def disconnect(self) -> None:
        """Close the database connection. Not implemented at Ph1.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101

    def execute(self, query: str, params: tuple[object, ...] = ()) -> list[dict[str, object]]:
        """Execute a query and return results. Not implemented at Ph1.

        Args:
            query: SQL query string.
            params: Bound query parameters.

        Returns:
            List of result row dicts.

        Raises:
            NotImplementedError: Always at Ph1.
        """
        raise NotImplementedError("MySQL integration is a Ph2+ deliverable.")  # noqa: EM101
