"""Exception package for ProjectBudgetinator.

Re-exports all canonical exception classes from ``src.exceptions.exceptions``
(§5 / §6.5 hierarchy) plus backward-compatible aliases for legacy call sites
that have not yet been migrated.  The legacy aliases will be removed in M7
when the old ``src/database/`` module is also deleted.

Canonical import form::

    from src.exceptions import WorkbookError
    from src.exceptions import ValidationError
    from src.exceptions import ProjectBudgetinatorError
"""

# ---------------------------------------------------------------------------
# M3.2 — Canonical §6.5 hierarchy re-exports
# ---------------------------------------------------------------------------
from .exceptions import (
    ProjectBudgetinatorError,
    TemplateError,
    WorkbookError,
    LockError,
    MaskEngineError,
    ValidationError,
    ConfigError,
    SecurityError,
    IntegrityError,
    BackupError,
)

# ---------------------------------------------------------------------------
# Backward-compatible aliases (legacy names → canonical class)
# These aliases allow existing call sites to keep functioning while M3.4
# call-site migration proceeds.  Remove in M7.
# ---------------------------------------------------------------------------

# budget_exceptions aliases
BudgetError = ProjectBudgetinatorError
BudgetFormatError = WorkbookError
BudgetDataError = ValidationError
BudgetCalculationError = ValidationError
BudgetValidationError = ValidationError
WorksheetAccessError = WorkbookError
CellAccessError = WorkbookError
StyleApplicationError = WorkbookError

# database_exceptions aliases
DatabaseError = IntegrityError
DatabaseConnectionError = IntegrityError
DatabaseTransactionError = IntegrityError
DatabaseDataError = ValidationError
DatabaseValidationError = ValidationError
DatabaseIntegrityError = IntegrityError

# ---------------------------------------------------------------------------
# Backward-compatible helper functions (from old database_exceptions)
# These helpers are still used by src/database/db_manager.py and
# src/database/models.py until those modules are migrated in M7.
# ---------------------------------------------------------------------------
from .exceptions import (  # noqa: E402 — helpers consolidated into exceptions.py in M3.5
    DateTimeParsingError,
    JSONProcessingError,
    handle_database_exception,
    safe_datetime_parse,
    safe_json_loads,
    safe_json_dumps,
    handle_budget_exception,
)

__all__ = [
    # §6.5 canonical hierarchy
    "ProjectBudgetinatorError",
    "TemplateError",
    "WorkbookError",
    "LockError",
    "MaskEngineError",
    "ValidationError",
    "ConfigError",
    "SecurityError",
    "IntegrityError",
    "BackupError",
    # backward-compat aliases (remove in M7)
    "BudgetError",
    "BudgetFormatError",
    "BudgetDataError",
    "BudgetCalculationError",
    "BudgetValidationError",
    "WorksheetAccessError",
    "CellAccessError",
    "StyleApplicationError",
    "DatabaseError",
    "DatabaseConnectionError",
    "DatabaseTransactionError",
    "DatabaseDataError",
    "DatabaseValidationError",
    "DatabaseIntegrityError",
    # helpers (remove in M7)
    "DateTimeParsingError",
    "JSONProcessingError",
    "handle_budget_exception",
    "handle_database_exception",
    "safe_datetime_parse",
    "safe_json_loads",
    "safe_json_dumps",
]
