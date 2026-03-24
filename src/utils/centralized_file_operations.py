"""Centralized file operations for all secure file I/O in ProjectBudgetinator.

This is the canonical module for all file operations in the application.
It provides a unified, security-validated interface for opening, saving, and
validating Excel workbook files.

All other modules MUST import from this module. Do not call openpyxl
load_workbook or save() directly without going through these functions.

Functions:
    safe_file_operation: Core function for all secure file operations.
    safe_open_workbook:  Safely open Excel workbooks with validation.
    safe_save_workbook:  Safely save workbooks with path validation.
    validate_file_path:  Validate file paths for security compliance.
"""

import logging
from typing import Any, Optional, Tuple

from utils.security_validator import SecurityValidator

logger = logging.getLogger(__name__)


def safe_file_operation(
    operation_type: str, file_path: str, **kwargs
) -> Tuple[bool, Optional[Any], Optional[str]]:
    """Perform a secure file operation with validation and error handling.

    Args:
        operation_type: One of 'open', 'save', or 'validate'.
        file_path: Path to the target file.
        **kwargs: For 'save' operations, pass workbook=<openpyxl.Workbook>.

    Returns:
        Tuple of (success, result, error_message).
        - 'open'     -> result is an openpyxl.Workbook or None.
        - 'save'     -> result is the saved file path string or None.
        - 'validate' -> result is the validated path string or None.
    """
    try:
        if operation_type in ("open", "load"):
            is_valid, error_msg = SecurityValidator.validate_excel_file(file_path)
            if not is_valid:
                logger.warning(
                    "Security validation failed for %s: %s (file: %s)",
                    operation_type, error_msg, file_path,
                )
                return False, None, f"Security validation failed: {error_msg}"

        try:
            safe_path = SecurityValidator.validate_file_path(file_path)
        except ValueError as exc:
            logger.warning(
                "File path validation failed for %s: %s (file: %s)",
                operation_type, str(exc), file_path,
            )
            return False, None, f"Invalid file path: {str(exc)}"

        if operation_type == "open":
            from openpyxl import load_workbook  # noqa: PLC0415
            workbook = load_workbook(safe_path)
            logger.info("Successfully opened workbook: %s", safe_path)
            return True, workbook, None

        if operation_type == "save":
            workbook = kwargs.get("workbook")
            if not workbook:
                return False, None, "No workbook provided for save operation"
            if not safe_path.lower().endswith(".xlsx"):
                safe_path += ".xlsx"
            workbook.save(safe_path)
            logger.info("Successfully saved workbook: %s", safe_path)
            return True, safe_path, None

        if operation_type == "validate":
            logger.info("File path validation successful: %s", safe_path)
            return True, safe_path, None

        return False, None, f"Unknown operation type: {operation_type}"

    except Exception as exc:  # pylint: disable=broad-except
        logger.error(
            "File operation failed - %s: %s (file: %s)",
            operation_type, str(exc), file_path,
        )
        return False, None, f"Operation failed: {str(exc)}"


def safe_open_workbook(file_path: str) -> Tuple[bool, Optional[Any], Optional[str]]:
    """Safely open an Excel workbook with security validation.

    Args:
        file_path: Path to the Excel file.

    Returns:
        Tuple of (success, workbook, error_message).
    """
    return safe_file_operation("open", file_path)


def safe_save_workbook(
    workbook: Any, file_path: str
) -> Tuple[bool, Optional[str], Optional[str]]:
    """Safely save an Excel workbook with path validation.

    Args:
        workbook: The openpyxl Workbook object to save.
        file_path: Destination path for the saved file.

    Returns:
        Tuple of (success, saved_path, error_message).
    """
    return safe_file_operation("save", file_path, workbook=workbook)


def validate_file_path(file_path: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """Validate a file path for security compliance.

    Args:
        file_path: Path to validate.

    Returns:
        Tuple of (success, validated_path, error_message).
    """
    return safe_file_operation("validate", file_path)
