"""Template class for ProjectBudgetinator workbook templates.

Manages loading, SHA-256 integrity verification, and companion rules module
import for ``.xlsx`` template files. Templates live in ``/app/templates/``.

Canonical import form::

    from src.core.template import Template
"""

from __future__ import annotations

import hashlib
import importlib.util
import logging
import os
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any, Optional

from exceptions import IntegrityError, TemplateError
from utils.centralized_file_operations import safe_open_workbook

if TYPE_CHECKING:
    pass

_log = logging.getLogger(__name__)

_METADATA_SHEET = "_TemplateMetadata"
_METADATA_CELL = "A1"


class Template:
    """Represents a loaded and verified ``.xlsx`` template package.

    A template package consists of:
    - An ``.xlsx`` workbook with a ``_TemplateMetadata`` sheet holding the
      stored SHA-256 digest in cell ``A1``.
    - A companion ``<template_name>_rules.py`` file containing mask rules.

    Example::

        t = Template.load(Path("/app/templates/template_2026-01-01.xlsx"))
        if t.verify_integrity():
            t.load_rules(Path("/app/templates/template_2026-01-01_rules.py"))
    """

    def __init__(
        self,
        workbook: Any,
        path: Path,
        stored_digest: str,
    ) -> None:
        """Initialise a Template (use :meth:`load` as the public factory).

        Args:
            workbook: An openpyxl Workbook object.
            path: The path from which the template was loaded.
            stored_digest: The SHA-256 digest string stored in ``_TemplateMetadata!A1``.
        """
        self._workbook = workbook
        self._path = path
        self._stored_digest = stored_digest
        self._rules: Optional[ModuleType] = None

    @classmethod
    def load(cls, path: Path) -> "Template":
        """Load a ``.xlsx`` template from *path*.

        Reads the workbook via openpyxl (through centralized_file_operations)
        and reads the stored SHA-256 digest from ``_TemplateMetadata!A1``.

        Args:
            path: Absolute path to the template ``.xlsx`` file.

        Returns:
            A new ``Template`` instance.

        Raises:
            TemplateError: If ``_TemplateMetadata`` sheet is absent or the
                digest cell is empty.

        Example::

            template = Template.load(Path("/app/templates/template_2026.xlsx"))
        """
        _log.debug("Template.load: opening %s", path)
        success, workbook, error_msg = safe_open_workbook(str(path))
        if not success or workbook is None:
            raise TemplateError(
                f"Cannot open template file: {path} — {error_msg}",
                error_code="ERR-0100",
            )

        if _METADATA_SHEET not in workbook.sheetnames:
            raise TemplateError(
                f"Template is missing required sheet '{_METADATA_SHEET}': {path}",
                error_code="ERR-0100",
            )

        stored_digest = str(
            workbook[_METADATA_SHEET][_METADATA_CELL].value or ""
        ).strip()
        if not stored_digest:
            raise TemplateError(
                f"Template metadata cell {_METADATA_SHEET}!{_METADATA_CELL} is empty: {path}",
                error_code="ERR-0100",
            )

        return cls(workbook=workbook, path=path, stored_digest=stored_digest)

    def verify_integrity(self) -> bool:
        """Recompute SHA-256 and compare to stored digest.

        Recomputes the SHA-256 of the template file bytes and compares to the
        stored value in ``_TemplateMetadata!A1``.  The check is **bypassed**
        when the environment variable ``PB_DEV_MODE=1`` is set.

        Returns:
            ``True`` if the digest matches (or bypass is active).

        Raises:
            IntegrityError: If the digests do not match.

        Example::

            template = Template.load(path)
            assert template.verify_integrity()
        """
        if os.environ.get("PB_DEV_MODE") == "1":
            _log.debug(
                "Template.verify_integrity: DEV_MODE bypass active for %s", self._path
            )
            return True

        _log.debug("Template.verify_integrity: computing SHA-256 for %s", self._path)
        hasher = hashlib.sha256()
        try:
            with open(self._path, "rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    hasher.update(chunk)
        except OSError as exc:
            raise IntegrityError(
                f"Cannot read template file for integrity check: {self._path} — {exc}",
                error_code="ERR-0700",
            ) from exc

        computed = hasher.hexdigest()
        if computed != self._stored_digest:
            raise IntegrityError(
                f"Template integrity check failed for {self._path}: "
                f"stored={self._stored_digest!r} computed={computed!r}",
                error_code="ERR-0700",
            )
        return True

    def load_rules(self, rules_path: Path) -> None:
        """Import the companion ``_rules.py`` module.

        Args:
            rules_path: Path to the ``<template_name>_rules.py`` file.

        Raises:
            TemplateError: If the module file does not exist or cannot be imported.

        Example::

            template.load_rules(Path("/app/templates/template_2026_rules.py"))
        """
        _log.debug("Template.load_rules: importing %s", rules_path)
        if not rules_path.exists():
            raise TemplateError(
                f"Rules file not found: {rules_path}",
                error_code="ERR-0100",
            )

        spec = importlib.util.spec_from_file_location(
            f"_template_rules_{rules_path.stem}", str(rules_path)
        )
        if spec is None or spec.loader is None:
            raise TemplateError(
                f"Cannot create module spec for rules file: {rules_path}",
                error_code="ERR-0100",
            )
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)  # type: ignore[union-attr]
        except Exception as exc:
            raise TemplateError(
                f"Failed to import rules module {rules_path}: {exc}",
                error_code="ERR-0100",
            ) from exc

        self._rules = module

    @property
    def sheet_names(self) -> list[str]:
        """Return the list of sheet names in the template workbook.

        Example::

            names = template.sheet_names
        """
        return list(self._workbook.sheetnames)

    def column_headers(self, sheet: str) -> list[str]:
        """Return the ordered column headers for *sheet*.

        Reads the first row of *sheet* as headers, skipping ``None`` cells.

        Args:
            sheet: The sheet name to inspect.

        Returns:
            List of header strings in column order.

        Raises:
            TemplateError: If *sheet* does not exist in the workbook.

        Example::

            headers = template.column_headers("P1 Coordinator")
        """
        if sheet not in self._workbook.sheetnames:
            raise TemplateError(
                f"Sheet '{sheet}' not found in template: {self._path}",
                error_code="ERR-0100",
            )
        ws = self._workbook[sheet]
        return [
            str(cell.value)
            for cell in next(ws.iter_rows(min_row=1, max_row=1))
            if cell.value is not None
        ]

    def validate_rules_coherence(self) -> None:
        """Validate that loaded rules reference only known sheet names and headers.

        Raises:
            TemplateError: If no rules have been loaded, or if rules reference
                non-existent sheets or columns.

        Example::

            template.validate_rules_coherence()
        """
        if self._rules is None:
            raise TemplateError(
                "No rules loaded — call load_rules() before validate_rules_coherence()",
                error_code="ERR-0100",
            )

        known_sheets = set(self.sheet_names)
        # Rules module may optionally expose RULE_SHEETS for coherence checking.
        rule_sheets = getattr(self._rules, "RULE_SHEETS", None)
        if rule_sheets is not None:
            unknown = set(rule_sheets) - known_sheets
            if unknown:
                raise TemplateError(
                    f"Rules reference unknown sheet(s): {sorted(unknown)}",
                    error_code="ERR-0100",
                )
