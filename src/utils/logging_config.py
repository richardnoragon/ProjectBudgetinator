"""JSON structured-logging configuration for ProjectBudgetinator.

Configures all Python logging handlers, formatters, and levels at
application startup. Produces machine-readable JSON log entries suitable
for log aggregation (§9 Logging Architecture). Full implementation in M9.

Canonical import form:
    from src.utils.logging_config import configure_logging
"""

from __future__ import annotations


def configure_logging(level: str = "INFO", log_file: str | None = None) -> None:
    """Configure root logger with structured JSON output.

    Must be called once at application startup, before any other module
    emits log records.

    Args:
        level: Root log level name (e.g. ``"DEBUG"``, ``"INFO"``,
            ``"WARNING"``).  Passed through ``logging.getLevelName``.
        log_file: Optional absolute path to a rotating log file. When
            ``None`` only the console (stderr) handler is attached.

    Raises:
        NotImplementedError: Full implementation provided in M9.

    Example::

        from src.utils.logging_config import configure_logging
        configure_logging(level="DEBUG", log_file="/var/log/projectbudgetinator.log")
    """
    raise NotImplementedError("Implemented in M9")  # noqa: EM101
