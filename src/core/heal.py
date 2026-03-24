"""Startup heal log for ProjectBudgetinator.

Provides ``HealEvent`` dataclass for recording individual heal actions taken
during the startup sequence, and ``HealLog`` for accumulating them into a
session-scoped log that can be flushed to the structured logger.

Full implementation in M5 (core modules milestone). Canonical import form:
    from src.core.heal import HealEvent, HealLog
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class HealEvent:
    """Record of a single self-heal action taken during startup.

    Attributes:
        timestamp: ISO 8601 datetime string (``YYYY-MM-DDTHH:MM:SSZ``).
        condition: Short description of the condition that triggered the action.
        action: Description of the corrective action taken.
        level: Severity — one of ``"INFO"``, ``"WARNING"``, ``"CRITICAL"``.
        detail: Optional extended detail string (stack trace, path, etc.).

    Example::

        event = HealEvent(
            timestamp="2026-03-24T10:00:00Z",
            condition="user config absent",
            action="created minimal default config",
            level="WARNING",
        )
    """

    timestamp: str
    condition: str
    action: str
    level: str
    detail: str | None = None


class HealLog:
    """Accumulates HealEvent records for a single startup session.

    Collects events produced during the Phase 1 and Phase 2 startup heal
    sequences. After the startup checklist completes, ``flush_to_logger()``
    writes all events to the structured logger and ``summary_text()`` returns
    a human-readable summary for the §8.4 modal dialog.

    Full implementation in M5.
    """

    def __init__(self) -> None:
        """Initialise an empty HealLog."""
        self._events: list[HealEvent] = []

    def add(self, event: HealEvent) -> None:
        """Append a HealEvent to the log.

        Args:
            event: The HealEvent to record.

        Example::

            log = HealLog()
            log.add(HealEvent(timestamp="...", condition="...", action="...", level="INFO"))
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def flush_to_logger(self, logger: Any) -> None:
        """Write all accumulated events to *logger* and clear the log.

        Args:
            logger: A ``logging.Logger`` instance to write structured records to.

        Example::

            import logging
            log = HealLog()
            log.flush_to_logger(logging.getLogger(__name__))
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def has_actions(self) -> bool:
        """Return True if any events have been recorded.

        Example::

            log = HealLog()
            assert not log.has_actions()
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub

    def summary_text(self) -> str:
        """Return a human-readable summary for the §8.4 modal dialog.

        Format: ``"Startup passed with N warnings and M recoveries."``

        Example::

            log = HealLog()
            print(log.summary_text())
        """
        raise NotImplementedError("Implemented in M5")  # noqa: EM101 — placeholder stub
