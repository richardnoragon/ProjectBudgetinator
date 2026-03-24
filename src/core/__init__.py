"""Core package — canonical modules (§5) and non-canonical legacy modules.

Canonical (M5): App, crash_dialog, HealEvent, HealLog, MaskEngine, Template, Workbook.
Non-canonical (retained pending migration): PreferencesManager, diagnostics helpers,
init_application, setup_logging, create_project_folder.
"""

# --- Canonical M5 modules ---
from .error import App, crash_dialog
from .heal import HealEvent, HealLog
from .mask_engine import MaskEngine
from .template import Template
from .workbook import Workbook

# --- Non-canonical legacy modules (retained — see DEV-009) ---
from .diagnostics import (
    get_diagnostic_summary,
    run_config_check,
    run_directory_check,
    run_log_check,
)
from .initialize import init_application, setup_logging
from .preferences import PreferencesDialog, PreferencesManager
from .project import create_project_folder, initialize_project

__all__ = [
    # Canonical
    "App",
    "crash_dialog",
    "HealEvent",
    "HealLog",
    "MaskEngine",
    "Template",
    "Workbook",
    # Non-canonical (legacy)
    "PreferencesManager",
    "PreferencesDialog",
    "run_directory_check",
    "run_config_check",
    "run_log_check",
    "get_diagnostic_summary",
    "init_application",
    "setup_logging",
    "create_project_folder",
    "initialize_project",
]
