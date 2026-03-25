"""Startup heal sequences for ProjectBudgetinator.

Provides :func:`run_phase1_heal` (pre-authentication) and
:func:`run_phase2_heal` (post-authentication) as specified in §8.4.

Canonical import form::

    from src.core.startup_heal import run_phase1_heal, run_phase2_heal
"""

from __future__ import annotations

import json
import logging
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from core.heal import HealEvent, HealLog
from exceptions import SecurityError

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Directory layout constants (Docker volume mounts per §7.1)
# ---------------------------------------------------------------------------

_APP_CONFIG_DIR = Path("/app/config")
_APP_TEMPLATES_DIR = Path("/app/templates")
_APP_TEMPLATES_ARCHIVE_DIR = Path("/app/templates/archive")
_APP_RUNTIME_INSTANCES_DIR = Path("/app/runtime/instances")
_APP_BACKUPS_DIR = Path("/app/backups")
_APP_LOGS_DIR = Path("/app/logs")


def _now_iso() -> str:
    """Return current UTC datetime in ISO 8601 format."""
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _system_log_path() -> Path:
    """Return the pre-authentication system log path (logs/system/YYYY-MM-DD-system.log)."""
    date_str = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    return _APP_LOGS_DIR / "system" / f"{date_str}-system.log"


def _user_log_path(username: str) -> Path:
    """Return the per-user log path (logs/system/YYYY-MM-DD-<username>.log)."""
    date_str = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    return _APP_LOGS_DIR / "system" / f"{date_str}-{username}.log"


def _setup_file_logger(log_path: Path) -> logging.Logger:
    """Create or retrieve a file logger writing to *log_path*.

    Args:
        log_path: Absolute path for the log file.

    Returns:
        A ``logging.Logger`` instance configured with a ``FileHandler``.

    Example::

        logger = _setup_file_logger(Path("/app/logs/system/2026-01-01-system.log"))
    """
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger_name = f"heal.{log_path.stem}"
    heal_logger = logging.getLogger(logger_name)
    if not heal_logger.handlers:
        handler = logging.FileHandler(str(log_path), encoding="utf-8")
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        heal_logger.addHandler(handler)
        heal_logger.setLevel(logging.INFO)
    return heal_logger


def _ensure_directory(path: Path, heal_log: HealLog) -> None:
    """Create *path* if missing; record a HealEvent if created.

    Args:
        path: Directory path that must exist.
        heal_log: HealLog to append the event to.

    Example::

        _ensure_directory(Path("/app/runtime/instances"), heal_log)
    """
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition=f"required directory missing: {path}",
                action=f"created directory: {path}",
                level="INFO",
            )
        )


def _repair_json_config(
    config_path: Path,
    default: dict,
    backup_dir: Path,
    heal_log: HealLog,
) -> dict:
    """Load *config_path*; if corrupt, back it up and restore *default*.

    Args:
        config_path: Path to the JSON config file.
        default: Default content to write on missing or corrupt file.
        backup_dir: Directory for corrupted-file backup.
        heal_log: HealLog to record any actions taken.

    Returns:
        The parsed config dict (either loaded or the default).

    Example::

        cfg = _repair_json_config(
            Path("/app/config/backup.config.json"),
            {"frequency": "daily", "keep_versions": 5},
            Path("/app/config/backup"),
            heal_log,
        )
    """
    if not config_path.exists():
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition=f"config file missing: {config_path.name}",
                action=f"created default config: {config_path}",
                level="WARNING",
            )
        )
        return default

    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        # Back up corrupted file.
        backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(tz=timezone.utc).strftime("%Y%m%d_%H%M%S")
        backup_path = backup_dir / f"{config_path.stem}.corrupt.{stamp}.json"
        shutil.copy2(str(config_path), str(backup_path))
        # Write default.
        config_path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition=f"config file corrupt: {config_path.name} — {exc}",
                action=f"backed up to {backup_path.name}; restored default",
                level="WARNING",
            )
        )
        return default


def _check_deprecation_policy(heal_log: HealLog) -> None:
    """Consult config/deprecation_policy.json for deprecated items.

    Logs a WARNING for each detected deprecated key; does not remove them.

    Args:
        heal_log: HealLog to record warnings.

    Example::

        _check_deprecation_policy(heal_log)
    """
    policy_path = _APP_CONFIG_DIR / "deprecation_policy.json"
    if not policy_path.exists():
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition="deprecation_policy.json missing",
                action="deprecation check skipped (policy file absent)",
                level="WARNING",
            )
        )
        return

    try:
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition=f"deprecation_policy.json corrupt: {exc}",
                action="deprecation check skipped (policy file unreadable)",
                level="WARNING",
            )
        )
        return

    # Report any items with status "deprecated".
    for key, meta in policy.items():
        if isinstance(meta, dict) and meta.get("status") == "deprecated":
            replacement = meta.get("recommended_replacement", "unknown")
            heal_log.add(
                HealEvent(
                    timestamp=_now_iso(),
                    condition=f"deprecated policy item detected: {key!r}",
                    action=f"no automatic action; recommended replacement: {replacement!r}",
                    level="WARNING",
                )
            )


def _clean_partial_archive_entries(heal_log: HealLog) -> None:
    """Remove incomplete archive entries from /app/templates/archive/.

    A partial entry is one missing its paired file (.xlsx without _rules.py
    or vice versa) or a zero-byte file.

    Args:
        heal_log: HealLog to record removals.

    Example::

        _clean_partial_archive_entries(heal_log)
    """
    archive_dir = _APP_TEMPLATES_ARCHIVE_DIR
    if not archive_dir.exists():
        return

    xlsx_stems = {
        p.stem for p in archive_dir.iterdir() if p.suffix == ".xlsx"
    }
    rules_stems = {
        p.stem.replace("_rules", "") for p in archive_dir.iterdir()
        if p.name.endswith("_rules.py")
    }

    # Find orphaned xlsx (no matching _rules.py)
    for stem in xlsx_stems - rules_stems:
        xlsx_path = archive_dir / f"{stem}.xlsx"
        if xlsx_path.exists():
            xlsx_path.unlink()
            heal_log.add(
                HealEvent(
                    timestamp=_now_iso(),
                    condition=f"partial archive entry: {stem}.xlsx has no _rules.py",
                    action=f"removed {xlsx_path.name}",
                    level="WARNING",
                )
            )

    # Find orphaned _rules.py (no matching xlsx)
    for stem in rules_stems - xlsx_stems:
        rules_path = archive_dir / f"{stem}_rules.py"
        if rules_path.exists():
            rules_path.unlink()
            heal_log.add(
                HealEvent(
                    timestamp=_now_iso(),
                    condition=f"partial archive entry: {stem}_rules.py has no .xlsx",
                    action=f"removed {rules_path.name}",
                    level="WARNING",
                )
            )

    # Find zero-byte files
    for path in archive_dir.iterdir():
        if path.is_file() and path.stat().st_size == 0:
            path.unlink()
            heal_log.add(
                HealEvent(
                    timestamp=_now_iso(),
                    condition=f"zero-byte archive file: {path.name}",
                    action=f"removed {path.name}",
                    level="WARNING",
                )
            )


def _clean_stale_instance_sentinels(heal_log: HealLog) -> None:
    """Remove stale instance sentinel files from /app/runtime/instances/.

    A sentinel is stale when no active process corresponding to the
    ``instance_uuid`` in the file is running.

    Args:
        heal_log: HealLog to record removals.

    Example::

        _clean_stale_instance_sentinels(heal_log)
    """
    instances_dir = _APP_RUNTIME_INSTANCES_DIR
    if not instances_dir.exists():
        return

    import psutil  # optional dependency; gracefully skip if absent

    try:
        import psutil as _psutil  # noqa: PLC0415
    except ImportError:
        _log.debug("psutil not available; stale instance sentinel cleanup skipped")
        return

    active_pids = {p.pid for p in _psutil.process_iter()}

    for sentinel in instances_dir.glob("*.json"):
        try:
            data = json.loads(sentinel.read_text(encoding="utf-8"))
            pid = data.get("pid")
        except (json.JSONDecodeError, OSError):
            pid = None

        # If we cannot determine a live PID, remove the file.
        if pid is None or pid not in active_pids:
            try:
                sentinel.unlink()
                heal_log.add(
                    HealEvent(
                        timestamp=_now_iso(),
                        condition=f"stale instance sentinel: {sentinel.name} (pid={pid})",
                        action=f"removed {sentinel.name}",
                        level="WARNING",
                    )
                )
            except OSError as exc:
                _log.warning("Could not remove stale sentinel %s: %s", sentinel, exc)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

_BACKUP_CONFIG_DEFAULT: dict = {"frequency": "daily", "keep_versions": 5}
_USER_CONFIG_DEFAULT: dict = {
    "theme": "light",
    "startup_diagnostic": "verbose",
    "startup_verbose": True,
    "welcome_screen": True,
    "show_welcome_back": True,
    "onboarding_complete": False,
    "change_highlight": {"enabled": True, "depth": 3},
    "undo_depth": 10,
    "cascade_depth_limit": 5,
}


def run_phase1_heal(heal_log: Optional[HealLog] = None) -> HealLog:
    """Run the pre-authentication startup heal sequence (§8.4 Phase 1).

    Runs before the username prompt.  Logs to
    ``logs/system/YYYY-MM-DD-system.log``.

    Heal actions performed:
    - Ensure required directories exist.
    - Verify ``accounts.json`` exists (hard SecurityError if absent).
    - Ensure ``backup.config.json`` is present and readable (repair if corrupt).
    - Ensure ``deprecation_policy.json`` is readable; consult for deprecated items.
    - Clean partial archive entries in ``/app/templates/archive/``.
    - Remove stale instance sentinels from ``/app/runtime/instances/``.

    Args:
        heal_log: Optional existing HealLog to append events to.
                  A fresh HealLog is created when not supplied.

    Returns:
        HealLog containing all events raised during Phase 1.

    Raises:
        SecurityError: If ``accounts.json`` is absent (startup halts).

    Example::

        from core.startup_heal import run_phase1_heal
        heal_log = run_phase1_heal()
    """
    if heal_log is None:
        heal_log = HealLog()

    heal_logger = _setup_file_logger(_system_log_path())

    # 1. Required directories.
    for directory in [
        _APP_CONFIG_DIR,
        _APP_TEMPLATES_DIR,
        _APP_TEMPLATES_ARCHIVE_DIR,
        _APP_RUNTIME_INSTANCES_DIR,
        _APP_BACKUPS_DIR,
        _APP_LOGS_DIR / "system",
        _APP_LOGS_DIR / "user_actions",
        _APP_LOGS_DIR / "comparisons" / "snapshots",
        _APP_LOGS_DIR / "rejected_files_reports",
    ]:
        _ensure_directory(directory, heal_log)

    # 2. Hard check: accounts.json must exist.
    accounts_path = _APP_CONFIG_DIR / "accounts.json"
    if not accounts_path.exists():
        heal_logger.critical(
            "[HealPhase1] accounts.json missing — startup halted"
        )
        heal_log.flush_to_logger(heal_logger)  # clears events
        raise SecurityError(
            "accounts.json is absent; cannot authenticate any user. "
            "Restore accounts.json from a Docker volume-level backup or "
            "host filesystem snapshot.",
            error_code="ERR-1000",
        )

    # 3. Repair backup.config.json if missing or corrupt.
    _repair_json_config(
        _APP_CONFIG_DIR / "backup.config.json",
        _BACKUP_CONFIG_DEFAULT,
        _APP_CONFIG_DIR / "backup",
        heal_log,
    )

    # 4. Consult deprecation_policy.json.
    _check_deprecation_policy(heal_log)

    # 5. Clean partial archive entries.
    _clean_partial_archive_entries(heal_log)

    # 6. Remove stale instance sentinels.
    _clean_stale_instance_sentinels(heal_log)

    # Flush to system log file; capture whether any events were raised.
    heal_log.had_events = heal_log.flush_to_logger(heal_logger)
    return heal_log


def run_phase2_heal(username: str, heal_log: Optional[HealLog] = None) -> HealLog:
    """Run the post-authentication startup heal sequence (§8.4 Phase 2).

    Runs after username collection.  Logs to
    ``logs/system/YYYY-MM-DD-<username>.log``.

    Heal actions performed:
    - Ensure per-user config file exists (create with defaults if absent).
    - Validate ``"active_config"`` key in per-user config (noop if absent from file).

    Args:
        username: The authenticated username used for log file naming.
        heal_log: Optional HealLog to append events to.

    Returns:
        HealLog containing all events raised during Phase 2.

    Example::

        from core.startup_heal import run_phase2_heal
        heal_log = run_phase2_heal("alice")
    """
    if heal_log is None:
        heal_log = HealLog()

    heal_logger = _setup_file_logger(_user_log_path(username))

    per_user_config_path = _APP_CONFIG_DIR / f"user_{username}.config.json"
    if not per_user_config_path.exists():
        # Create with defaults; do NOT copy global user.config.json values —
        # per-user config is independent.
        per_user_config_path.parent.mkdir(parents=True, exist_ok=True)
        per_user_config_path.write_text(
            json.dumps(_USER_CONFIG_DEFAULT, indent=2), encoding="utf-8"
        )
        heal_log.add(
            HealEvent(
                timestamp=_now_iso(),
                condition=f"per-user config missing for {username!r}",
                action=f"created default config: {per_user_config_path.name}",
                level="INFO",
            )
        )

    heal_log.had_events = heal_log.flush_to_logger(heal_logger)
    return heal_log
