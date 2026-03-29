"""Centralized file operations for all secure file I/O in ProjectBudgetinator.

This is the canonical module for all file operations in the application.
It provides a unified, security-validated interface for opening, saving, and
validating Excel workbook files as well as reading/writing JSON config files.

All other modules MUST import from this module. Do not call openpyxl
load_workbook or save() directly without going through these functions.
Do not use open(), Path.read_text(), or json.load() directly; use the
read_json_file() / write_json_file() helpers instead.

Functions:
    safe_file_operation:  Core function for all secure Excel file operations.
    safe_open_workbook:   Safely open Excel workbooks with validation.
    safe_save_workbook:   Safely save workbooks with path validation.
    validate_file_path:   Validate file paths for security compliance.
    read_json_file:       Read and parse a JSON text file.
    write_json_file:      Serialise a dict/list and write it to a JSON file.
    copy_file:            Copy a file from source to destination atomically.
"""

import json
import logging
import os
import shutil
import tempfile
from typing import Any, Optional, Tuple, Union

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


def read_json_file(path: "Union[str, os.PathLike[str]]") -> Any:
    """Read and parse a JSON file, returning the deserialised object.

    This is the canonical function for reading JSON files (config, accounts, etc.).
    Call sites MUST NOT use ``open()`` or ``Path.read_text()`` directly.

    Args:
        path: Absolute or relative path to the JSON file.

    Returns:
        Deserialised Python object (dict, list, …).

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file content is not valid JSON.
        OSError: On any other I/O failure.

    Example::

        from utils.centralized_file_operations import read_json_file

        data = read_json_file("/app/config/user.config.json")
    """
    str_path = os.fspath(path)
    logger.debug("read_json_file: reading %s", str_path)
    try:
        with open(str_path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        logger.error("read_json_file: file not found: %s", str_path)
        raise
    except json.JSONDecodeError as exc:
        logger.error("read_json_file: invalid JSON in %s: %s", str_path, exc)
        raise ValueError(f"Invalid JSON in {str_path}: {exc}") from exc
    except OSError as exc:
        logger.error("read_json_file: I/O error reading %s: %s", str_path, exc)
        raise


def write_json_file(
    data: Any,
    path: "Union[str, os.PathLike[str]]",
    *,
    indent: int = 2,
    atomic: bool = True,
) -> None:
    """Serialise *data* as JSON and write it to *path*.

    When *atomic* is ``True`` (the default) the content is written to a
    sibling ``.tmp`` file and then renamed with ``os.replace()``.  This
    prevents a corrupt config file if the process is killed mid-write.

    Call sites MUST NOT use ``open()`` or ``Path.write_text()`` directly.

    Args:
        data:   Python object to serialise (dict, list, …).
        path:   Absolute or relative destination path.
        indent: JSON indentation level (default 2).
        atomic: Use write-then-rename strategy (default True).

    Raises:
        TypeError: If *data* is not JSON-serialisable.
        OSError: On any other I/O failure.

    Example::

        from utils.centralized_file_operations import write_json_file

        write_json_file({"theme": "dark"}, "/app/config/user.config.json")
    """
    str_path = os.fspath(path)
    logger.debug("write_json_file: writing %s (atomic=%s)", str_path, atomic)
    try:
        serialised = json.dumps(data, indent=indent, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        logger.error("write_json_file: serialisation failed for %s: %s", str_path, exc)
        raise

    if atomic:
        parent = os.path.dirname(os.path.abspath(str_path))
        try:
            fd, tmp_path = tempfile.mkstemp(dir=parent, suffix=".tmp")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(serialised)
                os.replace(tmp_path, str_path)
            except Exception:  # noqa: BLE001
                # Remove orphaned temp file on any error
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise
        except OSError as exc:
            logger.error("write_json_file: I/O error writing %s: %s", str_path, exc)
            raise
    else:
        try:
            with open(str_path, "w", encoding="utf-8") as fh:
                fh.write(serialised)
        except OSError as exc:
            logger.error("write_json_file: I/O error writing %s: %s", str_path, exc)
            raise

    logger.info("write_json_file: wrote %s", str_path)


def copy_file(
    source: "Union[str, os.PathLike[str]]",
    destination: "Union[str, os.PathLike[str]]",
) -> None:
    """Copy *source* to *destination*, creating parent directories as needed.

    The copy is performed via a temporary file in the destination directory
    that is atomically renamed on completion, preventing a partial write
    from leaving a corrupt destination file.

    Call sites MUST NOT use ``shutil.copy``/``shutil.copy2`` directly;
    use this function instead.

    Args:
        source:      Path to the file to copy.
        destination: Full destination path (including filename).

    Raises:
        FileNotFoundError: If *source* does not exist.
        OSError: On any other I/O failure.

    Example::

        from utils.centralized_file_operations import copy_file

        copy_file("/app/workbooks/budget.xlsx", "/app/backups/budget_20260101T120000.xlsx")
    """
    src_str = os.fspath(source)
    dst_str = os.fspath(destination)
    logger.debug("copy_file: %s -> %s", src_str, dst_str)
    dst_parent = os.path.dirname(os.path.abspath(dst_str))
    os.makedirs(dst_parent, exist_ok=True)
    try:
        fd, tmp_path = tempfile.mkstemp(dir=dst_parent)
        try:
            os.close(fd)
            shutil.copy2(src_str, tmp_path)
            os.replace(tmp_path, dst_str)
        except Exception:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise
    except OSError as exc:
        logger.error("copy_file: I/O error copying %s to %s: %s", src_str, dst_str, exc)
        raise
    logger.info("copy_file: copied %s -> %s", src_str, dst_str)
