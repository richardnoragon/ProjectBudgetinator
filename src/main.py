"""ProjectBudgetinator Main Application Module.

PyQt6 QApplication entry-point for ProjectBudgetinator.

This module replaces the Tkinter-era ``ProjectBudgetinator`` class with a
PyQt6 bootstrap that executes the full §8.4 / §9 canonical startup sequence:

1. Startup Heal Phase 1 (pre-auth) — repairs directories, config, checks accounts.json.
2. Startup Checklist (§9) — displays ✅/⚠️/❌ per step; collects username inline.
3. Startup Heal Phase 2 (post-auth) — per-user config init.
4. Greeting Screen (§9) — Welcome or Welcome Back variant.
5. Heal Recovery Summary (§8.4) — modal prompt if any actions were taken.
6. Main Window opens.

The Tkinter-era class ``ProjectBudgetinator`` and all ``tkinter`` imports have
been removed in M8 (Tkinter → PyQt6 Full Migration).

Example::

    # Run the application directly:
    python src/main.py

Note:
    Requires PyQt6.
"""

from __future__ import annotations

import json
import logging
import sys
import os
from pathlib import Path
from typing import Optional

# Ensure ``src/`` is on sys.path when run directly (python src/main.py).
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.error import App, crash_dialog
from core.heal import HealLog
from exceptions import SecurityError
from logger import setup_logging, get_structured_logger
from version import full_version_string

_log = get_structured_logger("ProjectBudgetinator.main")

# File type constants for M10 (file-open dialogs).
EXCEL_FILETYPES = [("Excel files", "*.xlsx;*.xls"), ("All files", "*.*")]
EXCEL_DEFAULT_EXT = ".xlsx"


def _install_excepthook(app: App) -> None:
    """Install ``sys.excepthook`` as a secondary crash handler.

    ``App.notify()`` handles exceptions inside the Qt event loop; this hook
    catches exceptions raised *outside* the loop (e.g., during top-level
    imports) so they also produce a crash dialog instead of a raw traceback.

    Args:
        app: The running ``App`` instance.

    Example::

        _install_excepthook(app)
    """
    def _hook(exc_type, exc_value, exc_tb):  # noqa: ANN001
        import traceback as _tb
        msg = "".join(_tb.format_exception(exc_type, exc_value, exc_tb))
        _log.critical("Unhandled exception via sys.excepthook:\n%s", msg)
        crash_dialog("ERR-0000", str(exc_value))
        sys.exit(1)

    sys.excepthook = _hook


def _load_user_config() -> dict:
    """Load the global user config from /app/config/user.config.json.

    Returns an empty dict if the file is absent or unreadable.

    Returns:
        Parsed user configuration dict.

    Example::

        cfg = _load_user_config()
    """
    config_path = Path("/app/config/user.config.json")
    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        _log.warning("Could not load user.config.json: %s", exc)
        return {}


def _run_startup(app: App) -> int:
    """Execute the §8.4 / §9 canonical application startup sequence.

    Steps:
    1. Setup logging and run Phase 1 heal (pre-auth).
    2. Show startup checklist; collect username.
    3. Run Phase 2 heal (post-auth).
    4. Show greeting screen (Welcome / Welcome Back).
    5. Show heal recovery summary if any actions were taken.
    6. Open main window and enter Qt event loop.

    Args:
        app: The running ``App`` instance.

    Returns:
        Exit code from ``app.exec()``.

    Example::

        sys.exit(_run_startup(app))
    """
    setup_logging()
    _log.info("ProjectBudgetinator starting", extra={"version": full_version_string()})

    # ------------------------------------------------------------------
    # Step 1: Phase 1 heal (pre-auth)
    # ------------------------------------------------------------------
    from core.startup_heal import run_phase1_heal, run_phase2_heal  # noqa: PLC0415

    phase1_log = HealLog()
    try:
        run_phase1_heal(phase1_log)
    except SecurityError as exc:
        crash_dialog("ERR-1000", str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001
        _log.exception("Phase 1 heal raised unexpected exception")
        crash_dialog("ERR-0002", f"Startup heal failed: {exc}")
        return 1

    # ------------------------------------------------------------------
    # Step 2: Startup checklist + username collection (§9)
    # ------------------------------------------------------------------
    try:
        from gui.startup_checklist import StartupChecklistDialog  # noqa: PLC0415
    except ImportError as exc:
        crash_dialog("ERR-0003", f"Failed to import StartupChecklistDialog: {exc}")
        return 1

    user_config = _load_user_config()
    verbose = user_config.get("startup_verbose", user_config.get("startup_diagnostic", "verbose")) != "silent"
    if isinstance(verbose, str):
        verbose = verbose.lower() != "silent"

    checklist = StartupChecklistDialog(verbose=bool(verbose))
    result = checklist.exec()

    if result != checklist.DialogCode.Accepted or not checklist.username:
        _log.info("Startup checklist cancelled; exiting.")
        return 0

    username: str = checklist.username
    _log.info("Username collected: %r", username)

    # ------------------------------------------------------------------
    # Step 3: Phase 2 heal (post-auth)
    # ------------------------------------------------------------------
    phase2_log = HealLog()
    try:
        run_phase2_heal(username, phase2_log)
    except Exception as exc:  # noqa: BLE001
        _log.exception("Phase 2 heal raised unexpected exception")
        # Non-fatal — log and continue.

    # Combine heal events for the recovery summary.
    any_heal_actions = getattr(phase1_log, "had_events", False) or getattr(phase2_log, "had_events", False)

    # ------------------------------------------------------------------
    # Step 4: Greeting screen (§9)
    # ------------------------------------------------------------------
    try:
        from gui.greeting_screen import GreetingScreenDialog  # noqa: PLC0415
    except ImportError as exc:
        _log.warning("Could not import GreetingScreenDialog: %s", exc)
        GreetingScreenDialog = None  # type: ignore[assignment,misc]

    if GreetingScreenDialog is not None:
        onboarding_complete = bool(user_config.get("onboarding_complete", False))
        show_welcome_back = bool(user_config.get("show_welcome_back", True))

        # Suppress Welcome Back screen if the user has disabled it.
        show_greeting = not onboarding_complete or show_welcome_back
        if show_greeting:
            greeting = GreetingScreenDialog(
                username=username,
                onboarding_complete=onboarding_complete,
                show_welcome_back=show_welcome_back,
            )
            greeting.exec()

    # ------------------------------------------------------------------
    # Step 5: Heal recovery summary (§8.4) — shown if any actions taken
    # ------------------------------------------------------------------
    if any_heal_actions:
        from PyQt6.QtWidgets import QMessageBox  # noqa: PLC0415

        result_box = QMessageBox()
        result_box.setWindowTitle("Startup Recovery")
        result_box.setIcon(QMessageBox.Icon.Information)
        result_box.setText(
            "We restored one or more configuration items to defaults due to errors.\n"
            "Would you like to view the details?"
        )
        result_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        result_box.exec()

    # ------------------------------------------------------------------
    # Step 6: Main window
    # ------------------------------------------------------------------
    try:
        from gui.main_window import MainWindow  # noqa: PLC0415
    except ImportError as exc:
        crash_dialog("ERR-0001", f"Failed to import MainWindow: {exc}")
        return 1

    window = MainWindow()
    window.show()
    return app.exec()


def main() -> None:
    """Application entry point.

    Creates the ``App`` instance, installs the excepthook, and runs the startup
    sequence.  ``sys.exit`` is called with the return value of ``app.exec()``.

    Example::

        main()
    """
    app = App(sys.argv)
    _install_excepthook(app)
    sys.exit(_run_startup(app))


if __name__ == "__main__":
    main()
