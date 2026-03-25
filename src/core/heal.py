"""Startup heal log for ProjectBudgetinator.

Provides ``HealEvent`` dataclass for recording individual heal actions taken
during the startup sequence, and ``HealLog`` for accumulating them into a
session-scoped log that can be flushed to the structured logger.

Canonical import form::

    from src.core.heal import HealEvent, HealLog
"""

from __future__ import annotations

from dataclasses import dataclass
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
        self._events.append(event)

    def flush_to_logger(self, logger: Any) -> bool:
        """Write all accumulated events to *logger*, clear the log, and return whether any events existed.

        Each event is logged at the level matching ``event.level``
        (``INFO`` / ``WARNING`` / ``CRITICAL``).  Unknown levels fall back to
        ``INFO``.  After flushing, the internal list is cleared.

        Args:
            logger: A ``logging.Logger`` instance to write structured records to.

        Returns:
            ``True`` if at least one event was flushed, ``False`` if the log
            was already empty.  Callers that need to show a recovery summary
            (§8.4) should check this return value *before* the list is cleared.

        Example::

            import logging
            log = HealLog()
            had_events = log.flush_to_logger(logging.getLogger(__name__))
        """
        _level_map = {
            "INFO": logger.info,
            "WARNING": logger.warning,
            "CRITICAL": logger.critical,
        }
        had_events = bool(self._events)
        for event in self._events:
            log_fn = _level_map.get(event.level.upper(), logger.info)
            if event.detail:
                log_fn(
                    "[HealLog] [%s] condition=%r action=%r detail=%r",
                    event.timestamp,
                    event.condition,
                    event.action,
                    event.detail,
                )
            else:
                log_fn(
                    "[HealLog] [%s] condition=%r action=%r",
                    event.timestamp,
                    event.condition,
                    event.action,
                )
        self._events.clear()
        return had_events

    def has_actions(self) -> bool:
        """Return True if any events have been recorded.

        Example::

            log = HealLog()
            assert not log.has_actions()
        """
        return len(self._events) > 0

    def summary_text(self) -> str:
        """Return a human-readable summary for the §8.4 modal dialog.

        Format: ``"Startup passed with N warnings and M recoveries."``
        Counts are derived from the current (not-yet-flushed) event list.

        Example::

            log = HealLog()
            print(log.summary_text())  # "Startup passed with 0 warnings and 0 recoveries."
        """
        warnings = sum(1 for e in self._events if e.level.upper() == "WARNING")
        criticals = sum(1 for e in self._events if e.level.upper() == "CRITICAL")
        recoveries = warnings + criticals
        return (
            f"Startup passed with {warnings} warning"
            f"{'s' if warnings != 1 else ''}"
            f" and {recoveries} "
            f"recover{'ies' if recoveries != 1 else 'y'}."
        )
