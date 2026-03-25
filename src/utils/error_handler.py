"""Centralized exception handling system for ProjectBudgetinator.

Provides consistent error handling across all modules with proper
logging, user feedback, and error recovery mechanisms.  All Tkinter
dialog calls have been replaced with PyQt6 :class:`QMessageBox` in M8.

Example::

    from utils.error_handler import setup_error_handling, handle_exceptions

    setup_error_handling()

    @handle_exceptions
    def my_operation():
        ...
"""

from __future__ import annotations

import functools
import logging
import traceback
import threading
from contextvars import ContextVar
from typing import Any, Callable, Optional

try:
    from PyQt6.QtWidgets import QMessageBox, QWidget
    _PYQT6_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PYQT6_AVAILABLE = False

# Import structured logging
from logger import get_structured_logger, LogContext

logger = get_structured_logger(__name__)

# Context variable for operation tracking
operation_id: ContextVar[str | None] = ContextVar("operation_id", default=None)


def _show_qt_error(title: str, message: str, parent: object = None) -> None:
    """Show a QMessageBox critical dialog, or log to stderr if PyQt6 absent."""
    if _PYQT6_AVAILABLE:
        pw = parent if isinstance(parent, QWidget) else None
        QMessageBox.critical(pw, title, message)  # type: ignore[arg-type]
    else:
        import sys
        print(f"ERROR — {title}: {message}", file=sys.stderr)


def _show_qt_warning(title: str, message: str, parent: object = None) -> None:
    """Show a QMessageBox warning dialog, or log to stderr if PyQt6 absent."""
    if _PYQT6_AVAILABLE:
        pw = parent if isinstance(parent, QWidget) else None
        QMessageBox.warning(pw, title, message)  # type: ignore[arg-type]
    else:
        import sys
        print(f"WARNING — {title}: {message}", file=sys.stderr)


def _show_qt_info(title: str, message: str, parent: object = None) -> None:
    """Show a QMessageBox information dialog, or log to stderr if PyQt6 absent."""
    if _PYQT6_AVAILABLE:
        pw = parent if isinstance(parent, QWidget) else None
        QMessageBox.information(pw, title, message)  # type: ignore[arg-type]
    else:
        print(f"INFO — {title}: {message}")


class ErrorContext:
    """Context information for error handling.

    Example::

        ctx = ErrorContext(operation="save_workbook", file_path="/data/budget.xlsx")
    """

    def __init__(
        self,
        operation: str | None = None,
        user_id: str | None = None,
        file_path: str | None = None,
        additional_info: dict | None = None,
    ) -> None:
        """Initialise error context.

        Args:
            operation: Name of the failing operation.
            user_id: Current username (for log correlation).
            file_path: File being processed, if any.
            additional_info: Extra key/value context for log entries.
        """
        self.operation = operation
        self.user_id = user_id
        self.file_path = file_path
        self.additional_info = additional_info or {}
        self.timestamp = logging.Formatter().formatTime(
            logging.LogRecord(
                name="", level=0, pathname="", lineno=0,
                msg="", args=(), exc_info=None,
            )
        )


class ValidationResult:
    """Result of validation operations.

    Example::

        result = ValidationResult()
        result.add_error("Name is required")
        if not result.valid:
            show_error("Validation", result.errors[0])
    """

    def __init__(
        self,
        valid: bool = True,
        errors: list[str] | None = None,
        warnings: list[str] | None = None,
    ) -> None:
        """Initialise with optional pre-populated lists.

        Args:
            valid: Initial validity state.
            errors: Pre-populated error messages.
            warnings: Pre-populated warning messages.
        """
        self.valid = valid
        self.errors: list[str] = errors or []
        self.warnings: list[str] = warnings or []

    def add_error(self, message: str) -> None:
        """Append an error and mark the result invalid.

        Args:
            message: Human-readable error description.
        """
        self.errors.append(message)
        self.valid = False

    def add_warning(self, message: str) -> None:
        """Append a warning (does not affect validity).

        Args:
            message: Human-readable warning description.
        """
        self.warnings.append(message)


class ErrorHandler:
    """Centralized error handling system.

    Example::

        handler = ErrorHandler()
        try:
            risky_operation()
        except Exception as exc:
            handler.log_error(exc)
            handler.show_error_dialog("Operation failed", str(exc))
    """

    def __init__(self, parent_window: object = None) -> None:
        """Initialise with an optional parent widget.

        Args:
            parent_window: Parent :class:`QWidget` for dialogs (or ``None``).
        """
        self.parent = parent_window
        self.logger = logging.getLogger(f"{__name__}.ErrorHandler")

    @staticmethod
    def generate_operation_id() -> str:
        """Generate a short unique operation ID for log correlation.

        Returns:
            8-character hex string.

        Example::

            op_id = ErrorHandler.generate_operation_id()
        """
        import uuid
        return str(uuid.uuid4())[:8]

    @staticmethod
    def set_operation_context(operation: str, **kwargs: Any) -> object:
        """Set operation context for error tracking.

        Args:
            operation: Name of the current operation.
            **kwargs: Additional context (currently unused).

        Returns:
            Context variable token (pass to :meth:`clear_operation_context`).
        """
        return operation_id.set(ErrorHandler.generate_operation_id())

    @staticmethod
    def clear_operation_context(token: object) -> None:
        """Clear operation context.

        Args:
            token: Token returned by :meth:`set_operation_context`.
        """
        operation_id.reset(token)  # type: ignore[arg-type]

    def log_error(
        self, exception: Exception, context: ErrorContext | None = None
    ) -> None:
        """Log an exception with structured context.

        Args:
            exception: The exception to log.
            context: Optional :class:`ErrorContext` with additional metadata.
        """
        if context is None:
            context = ErrorContext()

        log_entry = {
            "operation_id": operation_id.get(),
            "operation": context.operation,
            "user_id": context.user_id,
            "file_path": context.file_path,
            "error_type": type(exception).__name__,
            "error_message": str(exception),
            "traceback": traceback.format_exc(),
            "additional_info": context.additional_info,
            "timestamp": context.timestamp,
        }

        self.logger.error(
            "Error in %s: %s",
            context.operation or "unknown operation",
            exception,
            extra={"error_context": log_entry},
        )

    def show_error_dialog(
        self,
        title: str,
        message: str,
        detail: str | None = None,
        parent: object = None,
    ) -> None:
        """Show an error dialog to the user.

        Args:
            title: Dialog title.
            message: Primary error message.
            detail: Optional additional detail appended to message.
            parent: Optional parent widget.
        """
        full_msg = f"{message}\n\nDetails: {detail}" if detail else message
        _show_qt_error(title, full_msg, parent or self.parent)

    def show_warning_dialog(
        self, title: str, message: str, parent: object = None
    ) -> None:
        """Show a warning dialog.

        Args:
            title: Dialog title.
            message: Warning message.
            parent: Optional parent widget.
        """
        _show_qt_warning(title, message, parent or self.parent)

    def show_info_dialog(
        self, title: str, message: str, parent: object = None
    ) -> None:
        """Show an informational dialog.

        Args:
            title: Dialog title.
            message: Information message.
            parent: Optional parent widget.
        """
        _show_qt_info(title, message, parent or self.parent)


class ExceptionHandler:
    """Decorator-based exception handling system.

    Example::

        @ExceptionHandler.handle_exceptions(show_dialog=True)
        def load_workbook(path):
            ...
    """

    def __init__(self, parent_window: object = None) -> None:
        """Initialise with optional parent widget.

        Args:
            parent_window: Parent widget for dialogs.
        """
        self.error_handler = ErrorHandler(parent_window)

    @staticmethod
    def handle_exceptions(
        show_dialog: bool = True,
        log_error: bool = True,
        return_value: Any = None,
        parent: object = None,
    ) -> Callable:
        """Decorator for consistent exception handling.

        Args:
            show_dialog: Whether to show an error dialog on exception.
            log_error: Whether to log the exception.
            return_value: Value to return when an exception is caught.
            parent: Parent widget for dialogs.

        Returns:
            Decorator function.

        Example::

            @ExceptionHandler.handle_exceptions(return_value=False)
            def risky() -> bool:
                ...
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                try:
                    return func(*args, **kwargs)
                except FileNotFoundError as exc:
                    if log_error:
                        logger.error("File not found: %s", exc)
                    if show_dialog:
                        _show_qt_error("File Error", f"File not found: {exc}", parent)
                    return return_value
                except PermissionError as exc:
                    if log_error:
                        logger.error("Permission denied: %s", exc)
                    if show_dialog:
                        _show_qt_error("Permission Error", f"Permission denied: {exc}", parent)
                    return return_value
                except ValueError as exc:
                    if log_error:
                        logger.error("Invalid value: %s", exc)
                    if show_dialog:
                        _show_qt_error("Invalid Input", str(exc), parent)
                    return return_value
                except ConnectionError as exc:
                    if log_error:
                        logger.error("Connection error: %s", exc)
                    if show_dialog:
                        _show_qt_error("Connection Error", f"Connection failed: {exc}", parent)
                    return return_value
                except MemoryError as exc:
                    if log_error:
                        logger.error("Memory error: %s", exc)
                    if show_dialog:
                        _show_qt_error("Memory Error", "Insufficient memory to complete operation", parent)
                    return return_value
                except Exception as exc:
                    if log_error:
                        logger.exception("Unexpected error occurred")
                    if show_dialog:
                        _show_qt_error("Error", f"An unexpected error occurred: {exc}", parent)
                    return return_value
            return wrapper
        return decorator

    @staticmethod
    def handle_with_context(operation: str | None = None, **context_kwargs: Any) -> Callable:
        """Decorator with named operation context.

        Args:
            operation: Operation name for log correlation.
            **context_kwargs: Additional context keys forwarded to
                :class:`ErrorContext`.

        Returns:
            Decorator function.

        Example::

            @ExceptionHandler.handle_with_context(operation="save_partner")
            def save_partner(data):
                ...
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                token = None
                try:
                    token = ErrorHandler.set_operation_context(operation or func.__name__)
                    return func(*args, **kwargs)
                except Exception as exc:
                    error_handler = ErrorHandler()
                    error_handler.log_error(exc, ErrorContext(operation=operation or func.__name__, **context_kwargs))
                    raise
                finally:
                    if token:
                        ErrorHandler.clear_operation_context(token)
            return wrapper
        return decorator


class ValidationHandler:
    """Centralized validation utilities.

    Example::

        result = ValidationHandler.validate_file_path("/data/budget.xlsx")
        if not result.valid:
            show_error("Validation", result.errors[0])
    """

    @staticmethod
    def validate_file_path(file_path: str) -> ValidationResult:
        """Validate that *file_path* points to an existing Excel file.

        Args:
            file_path: Absolute or relative path to check.

        Returns:
            :class:`ValidationResult` with errors populated on failure.
        """
        result = ValidationResult()

        if not file_path:
            result.add_error("File path is required")
            return result

        import os
        if not os.path.exists(file_path):
            result.add_error(f"File does not exist: {file_path}")
        elif not os.path.isfile(file_path):
            result.add_error("Path is not a file")
        elif not file_path.lower().endswith((".xlsx", ".xls")):
            result.add_error("File must be an Excel file (.xlsx or .xls)")

        return result

    @staticmethod
    def validate_email(email: str) -> ValidationResult:
        """Validate basic email format.

        Args:
            email: Email address to validate.

        Returns:
            :class:`ValidationResult` with an error on bad format.
        """
        result = ValidationResult()
        if email and ("@" not in email or "." not in email.split("@")[-1]):
            result.add_error("Invalid email format")
        return result

    @staticmethod
    def validate_positive_number(value: str, field_name: str) -> ValidationResult:
        """Validate that *value* is a non-negative number.

        Args:
            value: String representation of the number.
            field_name: Label used in error messages.

        Returns:
            :class:`ValidationResult` with an error if not positive.
        """
        result = ValidationResult()
        try:
            num = float(value)
            if num < 0:
                result.add_error(f"{field_name} must be positive")
        except (ValueError, TypeError):
            result.add_error(f"{field_name} must be a valid number")
        return result


class RecoveryHandler:
    """Error recovery and retry mechanisms.

    Example::

        @RecoveryHandler.retry_on_exception(max_retries=3, delay=0.5)
        def flaky_network_call():
            ...
    """

    @staticmethod
    def retry_on_exception(max_retries: int = 3, delay: float = 1.0) -> Callable:
        """Decorator for retrying on exception with exponential back-off.

        Args:
            max_retries: Maximum number of retry attempts.
            delay: Base delay between retries in seconds.

        Returns:
            Decorator function.
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                import time
                last_exception: Exception | None = None
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except Exception as exc:
                        last_exception = exc
                        if attempt < max_retries:
                            logger.warning(
                                "Retry attempt %d/%d for %s: %s",
                                attempt + 1, max_retries, func.__name__, exc,
                            )
                            time.sleep(delay * (attempt + 1))
                        else:
                            logger.error(
                                "Max retries (%d) exceeded for %s: %s",
                                max_retries, func.__name__, exc,
                            )
                            raise last_exception
                return None
            return wrapper
        return decorator


# Convenience decorators
handle_exceptions = ExceptionHandler.handle_exceptions()
handle_with_context = ExceptionHandler.handle_with_context

# Global error handler instance
global_error_handler: ErrorHandler = ErrorHandler()


def setup_error_handling(parent_window: object = None) -> None:
    """Initialise the global error handling system.

    Args:
        parent_window: Optional parent :class:`QWidget` for dialogs.

    Example::

        setup_error_handling()
    """
    global global_error_handler
    global_error_handler = ErrorHandler(parent_window)
    logger.info("Error handling system initialized")


def get_error_handler() -> ErrorHandler:
    """Return the global :class:`ErrorHandler` instance.

    Returns:
        The singleton :class:`ErrorHandler`.

    Example::

        handler = get_error_handler()
        handler.show_error_dialog("Oops", "Something went wrong.")
    """
    return global_error_handler
