"""Template class for ProjectBudgetinator workbook templates.

Manages loading, SHA-256 integrity verification, and companion rules module
import for ``.xlsx`` template files. Templates live in ``/app/templates/``.

Full implementation in M5 (core modules milestone). Canonical import form:
    from src.core.template import Template
"""

from __future__ import annotations

from pathlib import Path


class Template:
    """Represents a loaded and verified ``.xlsx`` template package.

    A template package consists of:
    - An ``.xlsx`` workbook with a ``_TemplateMetadata`` sheet holding the
      stored SHA-256 digest in cell ``A1``.
    - A companion ``<template_name>_rules.py`` file containing mask rules.

    Full implementation in M5.

    Example::

        t = Template.load(Path("/app/templates/template_2026-01-01.xlsx"))
        if t.verify_integrity():
            t.load_rules(Path("/app/templates/template_2026-01-01_rules.py"))
    """

    @classmethod
    def load(cls, path: Path) -> "Template":
        """Load a ``.xlsx`` template from *path*.

        Reads the workbook via openpyxl and reads the stored SHA-256 digest
        from ``_TemplateMetadata!A1``.

        Args:
            path: Absolute path to the template ``.xlsx`` file.

        Returns:
            A new ``Template`` instance.

        Raises:
            TemplateError: If ``_TemplateMetadata`` sheet is absent.

        Example::

            template = Template.load(Path("/app/templates/template_2026.xlsx"))
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def verify_integrity(self) -> bool:
        """Recompute SHA-256 and compare to stored digest.

        Recomputes the SHA-256 of the template file contents (excluding
        ``_TemplateMetadata`` sheet) and compares to the stored value.
        Bypass is active when ``PB_DEV_MODE=1`` environment variable is set.

        Returns:
            True if the digest matches.

        Raises:
            IntegrityError: If the digests do not match.

        Example::

            template = Template.load(path)
            assert template.verify_integrity()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def load_rules(self, rules_path: Path) -> None:
        """Import the companion ``_rules.py`` module.

        Args:
            rules_path: Path to the ``<template_name>_rules.py`` file.

        Raises:
            TemplateError: If the module cannot be imported.

        Example::

            template.load_rules(Path("/app/templates/template_2026_rules.py"))
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    @property
    def sheet_names(self) -> list[str]:
        """Return the list of sheet names in the template workbook.

        Example::

            names = template.sheet_names
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def column_headers(self, sheet: str) -> list[str]:
        """Return the ordered column headers for *sheet*.

        Args:
            sheet: The sheet name to inspect.

        Returns:
            List of header strings in column order.

        Example::

            headers = template.column_headers("P1 Coordinator")
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def validate_rules_coherence(self) -> None:
        """Validate that loaded rules reference only known sheet names and headers.

        Raises:
            TemplateError: If rules reference non-existent sheets or columns.

        Example::

            template.validate_rules_coherence()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub
