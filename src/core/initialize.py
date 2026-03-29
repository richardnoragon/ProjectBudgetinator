"""Application initialization and setup.

Provides :func:`init_application` to bootstrap directory structure,
logging, preferences, and optional startup diagnostics.

All Tkinter widget code has been removed in M8; the diagnostics window
is implemented via PyQt6 in M9.

Example::

    from core.initialize import init_application
    config = init_application()
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from utils.config_utils import create_directory_structure, get_app_directory
from utils.dialog_utils import show_info
from core.diagnostics import get_diagnostic_summary
from core.preferences import PreferencesManager


def init_application() -> dict:
    """Initialise the application environment.

    Steps:
    1. Configure logging.
    2. Create directory structure and config files.
    3. Load user preferences.
    4. Show first-run welcome if applicable.
    5. Show diagnostics summary (PyQt6 in M9; plain log for now).

    Returns:
        Current user configuration dictionary.

    Example::

        config = init_application()
    """
    setup_logging()
    create_directory_structure()

    prefs_manager = PreferencesManager()
    current_config = prefs_manager.load_config()

    is_first_run = check_first_run()
    if is_first_run:
        show_first_run_message()

    if is_first_run or current_config.get("startup_diagnostic", "verbose") == "verbose":
        show_diagnostics()

    return current_config


def setup_logging() -> logging.Logger:
    """Configure application logging.

    Creates the log directory if necessary and adds both a file handler
    and a stream handler at INFO level.

    Returns:
        The root ``ProjectBudgetinator`` logger.

    Example::

        logger = setup_logging()
    """
    log_dir = os.path.join(get_app_directory(), "logs", "system")
    os.makedirs(log_dir, exist_ok=True)

    log_path = os.path.join(log_dir, "application.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler(),
        ],
    )

    return logging.getLogger("ProjectBudgetinator")


def check_first_run() -> bool:
    """Return ``True`` on the very first launch (application directory absent).

    Example::

        if check_first_run():
            show_first_run_message()
    """
    app_dir = os.path.join(str(Path.home()), "ProjectBudgetinator")
    return not os.path.exists(app_dir)


def show_first_run_message() -> None:
    """Show the welcome message for first-time users via :func:`show_info`.

    Example::

        show_first_run_message()
    """
    show_info(
        "Welcome",
        "Welcome to ProjectBudgetinator!\n\n"
        "This appears to be your first time running the program. "
        "The necessary directories and config files have been created.",
    )


def show_diagnostics() -> None:
    """Log the diagnostic summary.

    The full PyQt6 diagnostics window is implemented in M9.  For M8 the
    summary is written to the application log only.

    Example::

        show_diagnostics()
    """
    report = get_diagnostic_summary()
    if report:
        logger = logging.getLogger("ProjectBudgetinator.diagnostics")
        for category, detail in report.items():
            logger.info("Diagnostics [%s]: %s", category, detail)
