"""PartnerRegistry: partner sheet detection and WP column scan (§2.2a).

Implements the file-open structure detection described in §2.2a of the
Constitution: scans an openpyxl workbook to initialise the in-memory partner
registry and work-package count.

Partner sheets are identified by the regular expression ``^P(\\d+)\\s`` on
sheet names (full-integer extraction, not prefix matching).

WP columns are scanned left-to-right on each relevant sheet, stopping at the
first header that is *not* a positive integer and *not* exactly ``"Total"`` or
``"Sum"`` (case-insensitive).  WP columns must form a contiguous left-to-right
integer block beginning at column index 0.

Results are cached per open file.  Call ``clear()`` to reset the cache when the
file is closed.

Canonical import form::

    from src.core.partner_registry import PartnerRegistry
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any, Optional

_log = logging.getLogger(__name__)

# Regex for full-integer extraction from partner sheet names.
_PARTNER_PATTERN = re.compile(r"^P(\d+)\s")

# Headers that terminate WP scanning (case-insensitive).
_WP_TERMINATORS = {"total", "sum"}


@dataclass
class PartnerRecord:
    """A single partner sheet entry in the registry.

    Attributes:
        number: Numeric partner identifier (e.g., ``1`` for ``P1 Coordinator``).
        sheet_name: Full sheet name as it appears in the workbook (e.g.,
            ``"P1 Coordinator"``).
        acronym: Partner acronym — everything after the first space in the sheet
            name (e.g., ``"Coordinator"`` for ``"P1 Coordinator"``).

    Example::

        record = PartnerRecord(number=2, sheet_name="P2 ACME", acronym="ACME")
    """

    number: int
    sheet_name: str
    acronym: str


class PartnerRegistry:
    """In-memory registry of partners and work-packages for one open file.

    Call ``scan(openpyxl_wb)`` immediately after structural validation passes.
    Access the results via ``partners``, ``partner_count``, and ``wp_count``.
    Call ``clear()`` when the file is closed.

    Args:
        None.  Instantiated and owned by ``Workbook``.

    Example::

        registry = PartnerRegistry()
        registry.scan(workbook.openpyxl_wb)
        print(registry.partner_count, registry.wp_count)
        registry.clear()
    """

    def __init__(self) -> None:
        """Initialise an empty registry."""
        self._partners: list[PartnerRecord] = []
        self._wp_count: int = 0
        self._scanned: bool = False

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def partners(self) -> list[PartnerRecord]:
        """Ordered list of detected partners (ascending by number).

        Example::

            for p in registry.partners:
                print(p.sheet_name)
        """
        return list(self._partners)

    @property
    def partner_count(self) -> int:
        """Number of detected partner sheets.

        Example::

            n = registry.partner_count
        """
        return len(self._partners)

    @property
    def wp_count(self) -> int:
        """Number of detected work packages.

        Returns 0 if no WP-containing sheet was found.

        Example::

            n = registry.wp_count
        """
        return self._wp_count

    @property
    def is_scanned(self) -> bool:
        """Return True if ``scan()`` has been called at least once.

        Example::

            if not registry.is_scanned:
                registry.scan(wb)
        """
        return self._scanned

    # ------------------------------------------------------------------
    # Core public methods
    # ------------------------------------------------------------------

    def scan(self, openpyxl_wb: Any) -> None:
        """Scan *openpyxl_wb* and populate the partner registry and WP count.

        Partner detection uses full-integer extraction (``^P(\\d+)\\s``) on
        every sheet name.  WP scanning runs on the first non-partner sheet
        that contains positive-integer column headers (see §2.2a).

        Partner financial sheets (``P<n> <acronym>``) are exempt from
        WP-column scanning.

        Results are stored in-memory and survive until ``clear()`` is called.

        Args:
            openpyxl_wb: An openpyxl workbook object (already loaded).

        Example::

            registry.scan(openpyxl_wb)
            print("Partners found:", registry.partner_count)
        """
        self._partners = []
        self._wp_count = 0
        self._scanned = True

        partner_sheet_names: set[str] = set()

        # Pass 1: identify partner sheets.
        for sheet_name in openpyxl_wb.sheetnames:
            match = _PARTNER_PATTERN.match(sheet_name)
            if match:
                number = int(match.group(1))
                # Acronym is everything after the first whitespace that follows P<n>.
                parts = sheet_name.split(maxsplit=1)
                acronym = parts[1] if len(parts) > 1 else ""
                self._partners.append(
                    PartnerRecord(
                        number=number,
                        sheet_name=sheet_name,
                        acronym=acronym,
                    )
                )
                partner_sheet_names.add(sheet_name)
                _log.debug(
                    "PartnerRegistry.scan: found partner P%s — %r",
                    number,
                    sheet_name,
                )

        # Sort partners ascending by number.
        self._partners.sort(key=lambda r: r.number)
        _log.info(
            "PartnerRegistry.scan: %d partner(s) detected", len(self._partners)
        )

        # Pass 2: WP scan on non-partner sheets.
        # Scan every non-partner, non-reserved sheet; use the first one that
        # yields a positive WP count (§2.2a: WP columns must start at column 0).
        reserved = {"ProjectBudgetinator", "_TemplateMetadata"}
        for sheet_name in openpyxl_wb.sheetnames:
            if sheet_name in partner_sheet_names or sheet_name in reserved:
                continue
            ws = openpyxl_wb[sheet_name]
            count = _scan_wp_columns(ws)
            if count > 0:
                self._wp_count = count
                _log.info(
                    "PartnerRegistry.scan: %d WP(s) detected in sheet %r",
                    count,
                    sheet_name,
                )
                break

        if self._wp_count == 0:
            _log.info("PartnerRegistry.scan: no WP-containing sheet found")

    def add_partner(self, number: int, sheet_name: str, acronym: str) -> None:
        """Register a newly created partner mid-session (§2.2a live update).

        Called by Add Partner flow after the sheet has passed schema validation
        and been added to the workbook.  Does not re-scan the full workbook.

        Args:
            number: Numeric partner identifier.
            sheet_name: Full sheet name (``"P<number> <acronym>"``).
            acronym: Partner acronym.

        Raises:
            ValueError: If a partner with *number* already exists.

        Example::

            registry.add_partner(3, "P3 CORP", "CORP")
        """
        existing_numbers = {p.number for p in self._partners}
        if number in existing_numbers:
            raise ValueError(
                f"Partner P{number} already registered (collision)."
            )
        self._partners.append(
            PartnerRecord(number=number, sheet_name=sheet_name, acronym=acronym)
        )
        self._partners.sort(key=lambda r: r.number)
        _log.info("PartnerRegistry.add_partner: registered P%s %r", number, sheet_name)

    def remove_partner(self, number: int) -> None:
        """Remove a partner from the registry (used by Delete Partner flow).

        Args:
            number: Numeric identifier of the partner to remove.

        Raises:
            ValueError: If no partner with *number* exists.

        Example::

            registry.remove_partner(3)
        """
        before = len(self._partners)
        self._partners = [p for p in self._partners if p.number != number]
        if len(self._partners) == before:
            raise ValueError(f"No registered partner with number {number}.")
        _log.info("PartnerRegistry.remove_partner: removed P%s", number)

    def has_partner(self, number: int) -> bool:
        """Return True if partner *number* is registered.

        Args:
            number: Numeric partner identifier.

        Returns:
            ``True`` if found, ``False`` otherwise.

        Example::

            if registry.has_partner(2):
                print("P2 exists")
        """
        return any(p.number == number for p in self._partners)

    def get_partner(self, number: int) -> Optional[PartnerRecord]:
        """Return the ``PartnerRecord`` for *number*, or ``None`` if absent.

        Args:
            number: Numeric partner identifier.

        Returns:
            ``PartnerRecord`` or ``None``.

        Example::

            record = registry.get_partner(1)
        """
        for p in self._partners:
            if p.number == number:
                return p
        return None

    def clear(self) -> None:
        """Clear all cached scan results.

        Call when the workbook is closed.  After calling this, ``is_scanned``
        returns ``False`` and all counts return to 0.

        Example::

            registry.clear()
        """
        self._partners = []
        self._wp_count = 0
        self._scanned = False
        _log.info("PartnerRegistry.clear: registry cleared")


# ------------------------------------------------------------------
# Module-level scan helper
# ------------------------------------------------------------------


def _scan_wp_columns(ws: Any) -> int:
    """Scan the first row of *ws* for a contiguous positive-integer WP block.

    Scanning starts at column 1 (the leftmost column, index 0 per §2.2a) and
    stops at the first header that is:
    - ``"Total"`` or ``"Sum"`` (case-insensitive), OR
    - not a positive integer.

    Args:
        ws: An openpyxl ``Worksheet`` object.

    Returns:
        Count of WP columns found (``0`` if the leftmost cell is not a positive
        integer).

    Example::

        count = _scan_wp_columns(openpyxl_wb["Budget Overview"])
    """
    count = 0
    max_col = ws.max_column or 0

    for col_idx in range(1, max_col + 1):
        raw = ws.cell(row=1, column=col_idx).value
        if raw is None:
            break

        header = str(raw).strip()

        # Terminator: "Total" or "Sum" — stop scan (do not count this column).
        if header.lower() in _WP_TERMINATORS:
            break

        # Must be a positive integer string to count as a WP column.
        try:
            value = int(header)
            if value <= 0:
                break
            count += 1
        except (ValueError, TypeError):
            break

    return count
