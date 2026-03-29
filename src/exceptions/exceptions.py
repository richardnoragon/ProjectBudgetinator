"""ProjectBudgetinator canonical exception hierarchy.

All application-level exceptions inherit from ``ProjectBudgetinatorError``.
No external code may catch ``Exception`` or ``BaseException`` directly —
it must catch the most specific subclass applicable.

Error code catalogue: see ``docs/error_codes.md``.

Canonical import form (never deep-import from this module directly)::

    from src.exceptions import WorkbookError
    from src.exceptions import ValidationError
    from src.exceptions import ProjectBudgetinatorError
"""

from __future__ import annotations

import logging

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------

class ProjectBudgetinatorError(Exception):
    """Base class for all ProjectBudgetinator application exceptions.

    Every exception raised by the application must inherit from this class so
    that top-level handlers can differentiate application errors from
    unexpected Python-runtime errors.

    Attributes:
        default_error_code: Class-level error code string (``ERR-NNNN``).
            Assigned automatically when ``error_code`` is ``None``.

    Args:
        message: Human-readable description of the error.
        error_code: Optional explicit ``ERR-NNNN`` code.  Defaults to
            ``default_error_code`` when not supplied.

    Example::

        raise ProjectBudgetinatorError("Unknown failure", error_code="ERR-0000")
    """

    default_error_code: str = "ERR-0000"

    def __init__(self, message: str, error_code: str | None = None) -> None:
        """Initialise with *message* and optional *error_code*."""
        super().__init__(message)
        self.message = message
        self.error_code: str = error_code if error_code is not None else self.default_error_code
        _log.error("[%s] %s", self.error_code, message)

    def __str__(self) -> str:
        """Return ``[ERR-NNNN] message`` representation."""
        return f"[{self.error_code}] {self.message}"


# ---------------------------------------------------------------------------
# Direct children of ProjectBudgetinatorError
# ---------------------------------------------------------------------------

class TemplateError(ProjectBudgetinatorError):
    """Raised when a template file is malformed, missing, or fails validation.

    Covers errors in reading the ``.xlsx`` template, mismatched sheet names,
    inability to locate mandated columns, or rules-file parse failures.

    Attributes:
        default_error_code: ``ERR-0100``

    Args:
        message: Description of the template problem.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise TemplateError(
            "Required sheet 'WP Summary' is missing from the template.",
            error_code="ERR-0101",
        )
    """

    default_error_code: str = "ERR-0100"


class WorkbookError(ProjectBudgetinatorError):
    """Raised when a workbook open, save, or consistency-check operation fails.

    ``WorkbookError`` is the parent of ``LockError``; catch ``WorkbookError``
    to handle both workbook I/O failures and lock conflicts in a single
    ``except`` clause.

    Attributes:
        default_error_code: ``ERR-0200``

    Args:
        message: Description of the I/O or consistency failure.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise WorkbookError("Workbook file not found: budget_2025.xlsx")
    """

    default_error_code: str = "ERR-0200"


class LockError(WorkbookError):
    """Raised when a ``.lock`` file conflict prevents workbook access.

    ``LockError`` is a subclass of ``WorkbookError``.  It is raised when
    another instance already holds the write lock, or when stale lock cleanup
    fails.

    Attributes:
        default_error_code: ``ERR-0210``

    Args:
        message: Description of the lock conflict.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise LockError(
            "budget_2025.xlsx is locked by user 'alice' since 2025-07-01T09:00:00.",
            error_code="ERR-0211",
        )
    """

    default_error_code: str = "ERR-0210"


class MaskEngineError(ProjectBudgetinatorError):
    """Raised when the mask / formula propagation engine detects an invalid state.

    Covers circular dependency detection, cascade depth exceeded, and
    formula-write failures.

    Attributes:
        default_error_code: ``ERR-0300``

    Args:
        message: Description of the mask engine problem.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise MaskEngineError(
            "Circular dependency detected: cell A1 → B1 → A1.",
            error_code="ERR-0301",
        )
    """

    default_error_code: str = "ERR-0300"


class ValidationError(ProjectBudgetinatorError):
    """Raised when user input or workbook data fails a validation rule.

    Used by ``src.validation`` modules and any code that enforces schema or
    domain rules (e.g. SUM_TOLERANCE check, partner acronym format).

    Attributes:
        default_error_code: ``ERR-0400``

    Args:
        message: Description of the validation failure.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise ValidationError(
            "Partner acronym 'ABC DEF' contains a space; only alphanumeric and "
            "hyphens are allowed.",
            error_code="ERR-0401",
        )
    """

    default_error_code: str = "ERR-0400"


class ConfigError(ProjectBudgetinatorError):
    """Raised when a configuration file is missing, unreadable, or malformed.

    Thrown by ``src.config.config_reader`` on missing ``app.config.json``
    or invalid JSON, and by ``src.config.config_writer`` on atomic-write
    failures.

    Attributes:
        default_error_code: ``ERR-0500``

    Args:
        message: Description of the configuration error.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise ConfigError(
            "app.config.json is missing the required 'template_path' key.",
            error_code="ERR-0501",
        )
    """

    default_error_code: str = "ERR-0500"


class SecurityError(ProjectBudgetinatorError):
    """Raised when an authentication, authorisation, or integrity check fails.

    Covers missing ``accounts.json``, password-hash mismatches, TOTP failures,
    and any attempt to access a resource without the required role.

    Attributes:
        default_error_code: ``ERR-0600``

    Args:
        message: Description of the security violation.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise SecurityError(
            "accounts.json is absent; cannot authenticate any user.",
            error_code="ERR-0601",
        )
    """

    default_error_code: str = "ERR-0600"


class IntegrityError(ProjectBudgetinatorError):
    """Raised when an internal data-integrity constraint is violated.

    Examples include duplicate row keys in the SQLite audit log, unexpected
    ``None`` values in mandatory fields, and hash-verification failures for
    committed workbook data.

    Attributes:
        default_error_code: ``ERR-0700``

    Args:
        message: Description of the integrity violation.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise IntegrityError(
            "Duplicate audit-log entry for event_id 4297.",
            error_code="ERR-0701",
        )
    """

    default_error_code: str = "ERR-0700"


class BackupError(ProjectBudgetinatorError):
    """Raised when a backup creation or verification operation fails.

    Thrown by ``src.services.backup_service`` when the backup directory is
    inaccessible, disk quota is exceeded, or checksum verification of a
    newly created archive fails.

    Attributes:
        default_error_code: ``ERR-0800``

    Args:
        message: Description of the backup failure.
        error_code: Explicit ``ERR-NNNN`` override (optional).

    Example::

        raise BackupError(
            "Backup directory '/data/backups' is not writable.",
            error_code="ERR-0801",
        )
    """

    default_error_code: str = "ERR-0800"


# ---------------------------------------------------------------------------
# Transitional helpers
# Originally defined in budget_exceptions.py / database_exceptions.py.
# Kept here until src/database/ is replaced by src/db/ in M7.
# ---------------------------------------------------------------------------

import json as _json
from datetime import datetime as _datetime
from typing import Any as _Any, Callable as _Callable, Dict as _Dict, Optional as _Optional
import functools as _functools


class DateTimeParsingError(ValidationError):
    """Transitional: raised when a datetime string cannot be parsed.

    Will be removed in M7 when ``src/database/`` is replaced by ``src/db/``.

    Attributes:
        default_error_code: ``ERR-0410``

    Args:
        message: Description of the parse failure.
        error_code: Explicit ``ERR-NNNN`` override (optional).
        datetime_string: The string that failed to parse.
        field_name: Field name for error context.
        expected_format: Expected datetime format string.

    Example::

        raise DateTimeParsingError(
            "Cannot parse '2025-13-01'", datetime_string="2025-13-01"
        )
    """

    default_error_code: str = "ERR-0410"

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        datetime_string: str | None = None,
        field_name: str | None = None,
        expected_format: str | None = None,
        **_kwargs: _Any,
    ) -> None:
        """Initialise DateTimeParsingError."""
        super().__init__(message, error_code)
        self.datetime_string = datetime_string
        self.field_name = field_name
        self.expected_format = expected_format


class JSONProcessingError(ValidationError):
    """Transitional: raised when JSON serialisation or deserialisation fails.

    Will be removed in M7 when ``src/database/`` is replaced by ``src/db/``.

    Attributes:
        default_error_code: ``ERR-0420``

    Args:
        message: Description of the JSON failure.
        error_code: Explicit ``ERR-NNNN`` override (optional).
        json_data: The JSON string (or fragment) that caused the failure.
        field_name: Field name for error context.
        operation: ``"serialize"`` or ``"deserialize"``.

    Example::

        raise JSONProcessingError(
            "Failed to deserialise preferences JSON.", operation="deserialize"
        )
    """

    default_error_code: str = "ERR-0420"

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        json_data: str | None = None,
        field_name: str | None = None,
        operation: str | None = None,
        **_kwargs: _Any,
    ) -> None:
        """Initialise JSONProcessingError."""
        super().__init__(message, error_code)
        self.json_data = json_data
        self.field_name = field_name
        self.operation = operation


def safe_datetime_parse(
    datetime_string: str, field_name: str = "datetime"
) -> _Optional[_datetime]:
    """Safely parse a datetime string, trying multiple formats.

    Args:
        datetime_string: String to parse.
        field_name: Field name for error context.

    Returns:
        Parsed ``datetime`` object, or ``None`` if the string is empty.

    Raises:
        DateTimeParsingError: When parsing fails and the string is non-empty.

    Example::

        dt = safe_datetime_parse("2025-07-01T09:00:00", "created_at")
    """
    if not datetime_string or datetime_string.strip() == "":
        return None

    try:
        return _datetime.fromisoformat(datetime_string)
    except ValueError as exc:
        for fmt in (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%d",
        ):
            try:
                return _datetime.strptime(datetime_string, fmt)
            except ValueError:
                continue
        raise DateTimeParsingError(
            f"Failed to parse datetime string for field '{field_name}'",
            datetime_string=datetime_string,
            field_name=field_name,
            expected_format="ISO 8601 or common datetime formats",
        ) from exc


def safe_json_loads(
    json_string: str, field_name: str = "json_data"
) -> _Optional[_Dict[str, _Any]]:
    """Safely deserialise a JSON string.

    Args:
        json_string: String to parse.
        field_name: Field name for error context.

    Returns:
        Parsed dict, or ``{}`` if *json_string* is empty.

    Raises:
        JSONProcessingError: When parsing fails and the string is non-empty.

    Example::

        data = safe_json_loads(row["preferences_data"], "preferences_data")
    """
    if not json_string or json_string.strip() == "":
        return {}
    try:
        return _json.loads(json_string)  # type: ignore[return-value]
    except _json.JSONDecodeError as exc:
        raise JSONProcessingError(
            f"Failed to parse JSON for field '{field_name}': {exc}",
            json_data=json_string,
            field_name=field_name,
            operation="deserialize",
        ) from exc
    except TypeError as exc:
        raise JSONProcessingError(
            f"Invalid JSON data type for field '{field_name}': {exc}",
            json_data=str(json_string),
            field_name=field_name,
            operation="deserialize",
        ) from exc


def safe_json_dumps(data: _Any, field_name: str = "json_data") -> str:
    """Safely serialise *data* to a JSON string.

    Args:
        data: Data to serialise.
        field_name: Field name for error context.

    Returns:
        JSON-encoded string.

    Raises:
        JSONProcessingError: When serialisation fails.

    Example::

        row["preferences_data"] = safe_json_dumps(user.preferences, "preferences")
    """
    try:
        return _json.dumps(data, default=str, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise JSONProcessingError(
            f"Failed to serialise data for field '{field_name}': {exc}",
            json_data=str(data),
            field_name=field_name,
            operation="serialize",
        ) from exc


def handle_budget_exception(func: _Callable) -> _Callable:
    """Decorator that converts common Python errors into ``ProjectBudgetinatorError``.

    Intended for use on budget-formatting handler methods.  Will be removed in
    M7 together with the legacy handler code.

    Args:
        func: The method to wrap.

    Returns:
        Wrapped callable.

    Example::

        @handle_budget_exception
        def apply_styles(self, ws: Worksheet) -> None: ...
    """
    @_functools.wraps(func)
    def _wrapper(*args: _Any, **kwargs: _Any) -> _Any:
        try:
            return func(*args, **kwargs)
        except ProjectBudgetinatorError:
            raise
        except ValueError as exc:
            raise ValidationError(
                f"Invalid data value in {func.__name__}: {exc}"
            ) from exc
        except KeyError as exc:
            raise ValidationError(
                f"Missing required data key in {func.__name__}: {exc}"
            ) from exc
        except TypeError as exc:
            raise ValidationError(
                f"Incorrect data type in {func.__name__}: {exc}"
            ) from exc
        except AttributeError as exc:
            raise WorkbookError(
                f"Missing attribute or method in {func.__name__}: {exc}"
            ) from exc
        except IndexError as exc:
            raise ValidationError(
                f"Index out of range in {func.__name__}: {exc}"
            ) from exc
        except Exception as exc:  # noqa: BLE001 — last-resort catch for decorator
            _log.exception("Unexpected error in %s", func.__name__)
            raise ProjectBudgetinatorError(
                f"Unexpected error in {func.__name__}: {exc}"
            ) from exc

    return _wrapper


def handle_database_exception(func: _Callable) -> _Callable:
    """Decorator that converts common Python errors into ``IntegrityError`` or ``ValidationError``.

    Intended for use on database-manager methods.  Will be removed in M7.

    Args:
        func: The method to wrap.

    Returns:
        Wrapped callable.

    Example::

        @handle_database_exception
        def get_user(self, user_id: int) -> User: ...
    """
    @_functools.wraps(func)
    def _wrapper(*args: _Any, **kwargs: _Any) -> _Any:
        try:
            return func(*args, **kwargs)
        except ProjectBudgetinatorError:
            raise
        except ValueError as exc:
            raise ValidationError(
                f"Invalid data value in {func.__name__}: {exc}"
            ) from exc
        except KeyError as exc:
            raise ValidationError(
                f"Missing required data key in {func.__name__}: {exc}"
            ) from exc
        except TypeError as exc:
            raise ValidationError(
                f"Incorrect data type in {func.__name__}: {exc}"
            ) from exc
        except Exception as exc:  # noqa: BLE001 — last-resort catch for decorator
            _log.exception("Unexpected error in %s", func.__name__)
            raise IntegrityError(
                f"Unexpected database error in {func.__name__}: {exc}"
            ) from exc

    return _wrapper

