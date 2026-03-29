# ProjectBudgetinator — Phase 1 Actionable Task List

**Target version**: `v0.1.0-alpha.2`  
**Source plan**: `docs/IMPLEMENTATION_PLAN_PH1.md`  
**Generated**: 2026-03-24  
**Ph1 gate**: OPEN — target tag `v0.1.0-alpha.2` on `master`

---

## How to Use This File

Work through milestones in dependency order per the critical path:

`M1` → `M2` → `{M3, M4}` → `M5` → `{M6, M7}` → `M8` → `M9` → `M10` → `{M11, M12}` → `M13`

M3 and M4 may execute in parallel after M2. M6 and M7 may execute in parallel after M5.
M11 and M12 may execute in parallel after M10.

Each milestone runs on a dedicated feature branch (`feature/<name>`). All branches merge
into `develop`; no direct commits to `develop` or `master`. Each merge commit body must
include: `Reviewed: §6.7 checklist passed.`

Mark items `[x]` as you complete them. Do **not** skip acceptance criteria checks.

---

## M1 — Python 3.12 Migration + Dependency Audit

**Feature branch**: `feature/python312-migration`  
**Dependency**: None — start here.  
**Resolves**: OPEN_ITEMS "Python EOL Migration (Q4.1/Q7.1) — HIGH PRIORITY"; "Python Dependency Version Policy (Q4.3/Q4.1) — HIGH PRIORITY"

- [ ] **M1.1** — Create `docs/python312_compat_review.md` (first commit on the branch):
  audit `requirements.txt` and `requirements-dev.txt` for Python 3.12 compatibility;
  confirm wheels exist for pandas, openpyxl, PyQt6, pytest, mypy, pylint, flake8,
  bandit, black, isort, bumpver, argon2-cffi. Document findings. Commit this first
  before any code change.

- [ ] **M1.2** — Edit `pyproject.toml`:
  - `requires-python = ">=3.12"`
  - `[tool.black] target-version = ["py312"]`
  - `[tool.bumpver] current_version = "0.1.0-alpha.1"` (leave at current; gate bump happens in M13)

- [ ] **M1.3** — Edit `mypy.ini`: `python_version = 3.12`

- [ ] **M1.4** — Edit `Dockerfile`: replace `FROM python:3.8-slim` with
  `FROM python:3.12-slim@sha256:<digest>`. Obtain the current digest from Docker Hub
  at migration time:
  ```
  docker pull python:3.12-slim
  docker images --digests python | findstr 3.12-slim
  ```

- [ ] **M1.5** — Re-pin `requirements.txt` under Python 3.12:
  ```
  pip install -r requirements.txt
  pip freeze > requirements.txt
  ```
  Review the output before committing; remove any dev-only packages that crept in.

- [ ] **M1.6** — Re-pin `requirements-dev.txt` under Python 3.12 similarly.

- [ ] **M1.7** — Run full static analysis suite and resolve any Python 3.12–specific
  findings introduced by the migration:
  ```
  python run_static_analysis.py
  ```
  Do not re-suppress existing errors; only resolve **new** errors introduced by the
  Python version change.

- [ ] **M1.8** — Update `docs/OPEN_ITEMS.md`: mark "Python EOL Migration" and "Python
  Dependency Version Policy" items `[x]`.

- [ ] **M1.9** — Create `docker-compose.dev.yml` (development override file per §7.3 / §4.3):
  sets `PB_DEV_MODE=1` to bypass the template SHA-256 integrity check at startup
  step 2 (developer convenience — never committed to the production compose file).
  Must be listed in `.gitignore` if it contains any secrets, or committed if it
  contains only non-secret overrides. Confirm `PB_DEV_MODE` is absent from (or
  explicitly commented out in) the production `docker-compose.yml`.

**Acceptance check**:
- [ ] `pyproject.toml` contains `requires-python = ">=3.12"` and `target-version = ["py312"]`
- [ ] `mypy.ini` contains `python_version = 3.12`
- [ ] `Dockerfile` `FROM` line references `python:3.12-slim@sha256:<digest>`
- [ ] `requirements.txt` and `requirements-dev.txt` both contain versions compatible with Python 3.12
- [ ] `docs/python312_compat_review.md` exists with compatibility findings
- [ ] Static analysis suite completes without new Python 3.12 errors
- [ ] `docker-compose.dev.yml` created; `PB_DEV_MODE=1` present; production `docker-compose.yml` does not expose `PB_DEV_MODE=1`

---

## M2 — Architecture Scaffold

**Feature branch**: `feature/arch-scaffold`  
**Dependency**: M1 complete (ensures correct Python target before stub code is written).  
**Resolves**: DEV-005, DEV-008, DEV-009, DEV-010 (partial), DEV-011 (partial), DEV-012 (partial), DEV-013, DEV-014 (partial)

> **Important**: M2 is a purely structural commit — no business logic. Every stub
> class/function must have a one-line Google-style docstring. No `# noqa` or
> `# type: ignore` without an inline explanatory comment.

### M2 — Exception stubs

- [ ] **M2.1** — Create `src/exceptions/exceptions.py` with module docstring only (full
  implementation in M3):
  ```python
  """All application exception classes for ProjectBudgetinator.

  Full hierarchy implemented in M3. Canonical import form:
      from src.exceptions import WorkbookError
  """
  ```

- [ ] **M2.2** — Update `src/exceptions/__init__.py` with placeholder comment:
  ```python
  # Re-exports populated in M3 (exception hierarchy milestone).
  # Canonical import form: from src.exceptions import WorkbookError
  ```

### M2 — Config stubs

- [ ] **M2.3** — Create stub `src/config/config_reader.py` (class `ConfigReader` with
  all public methods raising `ConfigError`; module docstring required).

- [ ] **M2.4** — Create stub `src/config/config_writer.py` (class `ConfigWriter` with
  all public methods raising `ConfigError`; module docstring required).

- [ ] **M2.5** — Create stub `src/config/defaults.py`:
  ```python
  """Default values for all user config keys (source of truth for first-run defaults)."""
  from typing import Any
  DEFAULTS: dict[str, Any] = {}  # Populated in M4
  ```

### M2 — Core stubs

- [ ] **M2.6** — Create stub `src/core/template.py` (class `Template` with stubbed
  public methods; module docstring required).

- [ ] **M2.7** — Create stub `src/core/workbook.py` (class `Workbook` with stubbed
  public methods; module docstring required).

- [ ] **M2.8** — Create stub `src/core/mask_engine.py` (class `MaskEngine` with stubbed
  public methods; module docstring required). Functional passthrough implemented
  fully in M5.

- [ ] **M2.9** — Create stub `src/core/error.py` (class `App(QApplication)` stub;
  `crash_dialog()` stub; module docstring required).

- [ ] **M2.10** — Create stub `src/core/heal.py` (`HealEvent` dataclass stub;
  `HealLog` class stub; module docstring required). Full implementation in M5.

### M2 — Auth stub

- [ ] **M2.11** — Ensure `src/auth/__init__.py` exposes `perform_mfa_if_enabled()` as
  a stub that returns `True` immediately (Ph1 no-op behaviour per §5 / §10). Add
  module and function docstrings if absent.

### M2 — Services stub

- [ ] **M2.12** — Create stub `src/services/backup_service.py` (class `BackupService`
  with stubbed public methods; module docstring required).

### M2 — `src/db/` placeholder stubs

- [ ] **M2.13** — Create `src/db/` directory with four Ph1 placeholder stub files:
  - `src/db/__init__.py` — empty placeholder with module docstring
  - `src/db/connection.py` — class `Connection`; every public method raises
    `NotImplementedError` **directly** (§5 — not via devtools, not returning None silently)
  - `src/db/schema.py` — class `Schema`; same rule
  - `src/db/audit_repository.py` — class `AuditRepository`; same rule
  > Note: `src/database/` is NOT removed here; call-site migration happens in M7.

### M2 — `src/validation/` package stubs

- [ ] **M2.14** — Create `src/validation/` package directory with stubs:
  - `src/validation/__init__.py` — empty or re-exports
  - `src/validation/schema_validator.py` — class `SchemaValidator` stubbed
  - `src/validation/input_validator.py` — class `InputValidator` stubbed
  - `src/validation/rules.py` — class `BaseRule` stubbed; constant
    `SUM_TOLERANCE: float = 0.01` defined (§8.2)
  > Note: `src/validation.py` flat file is NOT removed here; call-site migration
  > happens in M7.

### M2 — `src/gui/` PyQt6 canonical stubs

- [ ] **M2.15** — Create stub `src/gui/main_window.py`:
  ```python
  try:
      import src.devtools as _devtools
      _DEVTOOLS_AVAILABLE = True
  except ImportError:
      _DEVTOOLS_AVAILABLE = False
  ```
  Class `MainWindow(QMainWindow)` stubbed; conditional devtools import pattern must
  be present from the start (§9.1).

- [ ] **M2.16** — Create stub `src/gui/template_editor.py` (class `TemplateEditor(QDialog)`
  stubbed; module docstring required).

- [ ] **M2.17** — Create stub `src/gui/table_view.py` (class `TableView(QTableWidget)`
  stubbed; module docstring required).

### M2 — Utils verification + runtime directory

- [ ] **M2.18** — Verify `src/utils/centralized_file_operations.py`,
  `src/utils/logging_config.py`, and `src/utils/strings.py` all exist. Create any
  that are missing as empty stubs with module docstrings.

- [ ] **M2.19** — Create `runtime/instances/` directory with `.gitkeep` file (required
  by §8.4 startup heal rule for instance registration files).

**Acceptance check**:
- [ ] Every file listed in §2 — §5 architecture tree exists (stub or full)
- [ ] All stub classes/functions have Google-style docstrings
- [ ] `src/db/__init__.py`, `connection.py`, `schema.py`, `audit_repository.py` all exist
- [ ] `src/validation/__init__.py`, `schema_validator.py`, `input_validator.py`, `rules.py` all exist
- [ ] `src/gui/main_window.py` contains the approved devtools conditional import pattern
- [ ] `runtime/instances/.gitkeep` exists
- [ ] No new `# noqa`/`# type: ignore` added without inline comment

---

## M3 — Exception Hierarchy

**Feature branch**: `feature/exception-hierarchy`  
**Dependency**: M2 (stubs exist; no circular import risk).  
**Resolves**: DEV-005

- [ ] **M3.1** — Implement all 9 exception classes in `src/exceptions/exceptions.py`:
  ```
  ProjectBudgetinatorError (base)
  ├── TemplateError
  ├── WorkbookError
  │   └── LockError
  ├── MaskEngineError
  ├── ValidationError
  ├── ConfigError
  ├── SecurityError
  ├── IntegrityError
  └── BackupError
  ```
  Each class must accept `message: str` and `error_code: str | None = None` in
  `__init__`. Each class must have a full Google-style docstring with at least one
  usage example (§6.4 complex API rule). Assign a `default_error_code` class
  attribute (e.g., `ERR-0001`) to each — keep a running list for M11 (error_codes.md).

- [ ] **M3.2** — Update `src/exceptions/__init__.py` to re-export all 9 classes via
  the canonical short form. Deep import (`from src.exceptions.exceptions import ...`)
  must not be used anywhere in the codebase.

- [ ] **M3.3** — Audit all existing imports of `budget_exceptions.py` and
  `database_exceptions.py`. Create a migration map (existing type → canonical type):
  ```
  BudgetError             → ProjectBudgetinatorError
  BudgetValidationError   → ValidationError
  DatabaseError           → WorkbookError  (or IntegrityError where appropriate)
  DatabaseIntegrityError  → IntegrityError
  ...
  ```

- [ ] **M3.4** — Update all call sites to use the canonical hierarchy
  (`from src.exceptions import WorkbookError` etc.).

- [ ] **M3.5** — Delete `src/exceptions/budget_exceptions.py` and
  `src/exceptions/database_exceptions.py` once all call sites are migrated.

- [ ] **M3.6** — Initialise `docs/error_codes.md` (§6.5 / OPEN_ITEMS Q6.3 — must exist
  **before the first `ERR-NNNN` code is assigned in code**):
  - Create the file now, before exception classes receive `default_error_code` values.
  - Table header: `code`, `description`, `trigger_condition`, `user_facing_message`, `severity`.
  - Populate with all `default_error_code` values assigned so far in this milestone.
  - This supersedes the creation task previously listed in M11.3; M11.3 becomes a
    completeness-verification step only.
  > Cross-reference: OPEN_ITEMS "5th Round — New Deferred Items" → "docs/error_codes.md
  > Registry (Q6.3)"; DEV-015.

- [ ] **M3.7** — Mark DEV-005 `resolution_status = resolved` in `docs/deviations.md`.

**Acceptance check**:
- [ ] `grep -r "budget_exceptions\|database_exceptions" src/` returns no matches
- [ ] `from src.exceptions import WorkbookError` works from a Python REPL
- [ ] All 9 exception classes exist and have Google-style docstrings with usage examples
- [ ] `docs/error_codes.md` exists and contains a row for every `default_error_code` assigned in M3
- [ ] DEV-005 marked resolved in `docs/deviations.md`

---

## M4 — Config Modules (`src/config/`)

**Feature branch**: `feature/config-modules`  
**Dependency**: M3 (ConfigError and SecurityError must exist before implementing config methods).  
**Resolves**: DEV-008

- [ ] **M4.1** — Implement `src/config/defaults.py`: populate `DEFAULTS: dict[str, Any]`
  with all keys from §9.2 preferences table:
  `theme`, `startup_verbose`, `show_welcome_back`, `active_config`, `default_open_path`,
  `default_save_path`, `change_highlight` (nested: `enabled`, `depth`),
  `undo_depth` (default 10), `cascade_depth_limit` (default 5), `lock_timeout`,
  `journal_session_count`, `language`, `mismatch_export_mode`, `onboarding_complete`.
  Default values must exactly match §9.2 table defaults.

- [ ] **M4.2** — Implement `class ConfigReader` in `src/config/config_reader.py`:
  - `read_config(path: Path) -> dict[str, Any]` — reads JSON via `centralized_file_operations.py`; raises `ConfigError` on missing/corrupt file
  - `read_accounts(path: Path) -> list[dict[str, Any]]` — reads `accounts.json` (sole entry point per §7.1); raises `SecurityError` if file missing
  - `get_user_config(username: str, config_dir: Path) -> dict[str, Any]` — reads `user_<username>.config.json`, merging missing keys from `DEFAULTS`
  Full Google-style docstrings with usage examples required on all three methods.

- [ ] **M4.3** — Implement `class ConfigWriter` in `src/config/config_writer.py`:
  - `write_config(data: dict[str, Any], path: Path) -> None` — atomic write: write to
    `<path>.tmp` then `os.replace()` (never writes directly to target)
  - `write_accounts(data: list[dict[str, Any]], path: Path) -> None` — writes
    `accounts.json` (sole write entry point per §7.1); validates no plaintext
    `password_hash` values before writing
  Full Google-style docstrings with usage examples required.

- [ ] **M4.4** — Document in a commit the disposition decision for each of the 6
  non-canonical config modules:
  `config_integration.py`, `dynamic_config.py`, `workpackage_table_format.py`,
  `partner_table_format.py`, `fix_format.py`, `excel_mappings.py`.
  For each: migrate logic into a canonical module, OR retain under a new
  `docs/deviations.md` entry (`open` with rationale), OR delete.

- [ ] **M4.5** — Implement the disposition decisions from M4.4: migrate call sites and
  delete or retain each module accordingly. If all 6 are deleted, verify no broken
  imports remain.

- [ ] **M4.6** — Mark DEV-008 `resolution_status = resolved` in `docs/deviations.md`.

**Acceptance check**:
- [ ] `src/config/defaults.py` exports a `DEFAULTS` dict with all §9.2 keys
- [ ] `ConfigReader.read_accounts()` raises `SecurityError` (not `ConfigError`) when `accounts.json` is missing
- [ ] `ConfigWriter.write_config()` writes to a `.tmp` file then renames (verify in code review)
- [ ] All `config_reader.py` / `config_writer.py` file I/O routes through `centralized_file_operations.py`
- [ ] Disposition decision documented in a commit message or deviation entry
- [ ] DEV-008 marked resolved in `docs/deviations.md`

---

## M5 — Core Modules Skeleton (`src/core/`)

**Feature branch**: `feature/core-modules`  
**Dependency**: M3 (exception hierarchy, `docs/error_codes.md` initialised) and M4 (ConfigReader/ConfigWriter available).  
**Resolves**: DEV-009

### M5 — `src/core/heal.py`

- [ ] **M5.1** — Implement `HealEvent` dataclass in `src/core/heal.py`:
  fields: `timestamp: str` (ISO 8601), `condition: str`, `action: str`,
  `level: str` (one of `INFO`, `WARNING`, `CRITICAL`), `detail: str | None = None`.

- [ ] **M5.2** — Implement `HealLog` class in `src/core/heal.py`:
  - `add(event: HealEvent) -> None`
  - `flush_to_logger(logger: Any) -> None`
  - `has_actions() -> bool`
  - `summary_text() -> str` — returns text for the §8.4 modal dialog

### M5 — `src/core/error.py`

- [ ] **M5.3** — Implement `class App(QApplication)` in `src/core/error.py`:
  override `notify(receiver, event)` using `except BaseException:` (§6.5 — must be
  `BaseException` not `Exception`); on exception: structured log at CRITICAL,
  call `crash_dialog()`, call `sys.exit(1)`.

- [ ] **M5.4** — Implement `crash_dialog(error_code: str, message: str) -> None` in
  `src/core/error.py`: creates a modal `QMessageBox` with the error code and message.

### M5 — `src/core/template.py`

- [ ] **M5.5** — Implement `Template` class skeleton with:
  - `load(path: Path) -> "Template"` — loads `.xlsx` via openpyxl; reads
    `_TemplateMetadata!A1` for stored SHA-256; raises `TemplateError` if sheet absent
  - `verify_integrity() -> bool` — recomputes SHA-256 (excluding `_TemplateMetadata`
    sheet); compares to stored; raises `IntegrityError` on mismatch; bypassed when
    `PB_DEV_MODE=1` is set
  - `load_rules(rules_path: Path) -> None` — imports companion `_rules.py`
  - `sheet_names` property
  - `column_headers(sheet: str) -> list[str]` method
  - `validate_rules_coherence() -> None` method

### M5 — `src/core/workbook.py`

- [ ] **M5.6** — Implement `Workbook` class skeleton with:
  - `open(path: Path, template: Template) -> None` — file-open sequence per §9.3
  - `save(path: Path) -> None`
  - `validate_consistency() -> None` — sole caller of `mask_engine.validate_consistency()`
  - `startup_validate() -> None` — exposes mask engine startup validation entry point
  - `close() -> None` — releases `.lock` file, clears undo/redo stacks

### M5 — `src/core/mask_engine.py` — Ph1 functional passthrough

- [ ] **M5.7** — Implement `MaskEngine` as a **functional passthrough** per §12:
  ```
  __init__(rules: Any) -> None         — stores rules; does not execute them
  on_cell_commit(cell_ref, new_value)  → returns []  (no cascade at Ph1)
  validate_consistency() -> None       — no-op at Ph1
  check_circular_dependencies() -> None — no-op at Ph1
  check_cascade_depth(limit: int) -> None — no-op at Ph1
  write_formulas_on_save(workbook) -> None — no-op at Ph1
  ```
  All methods must be **fully typed and documented** (Google-style docstrings with
  usage examples on complex methods per §6.4). Must **not** raise `NotImplementedError`.
  Must meet **80% branch coverage** at the Ph1 gate (§12).

### M5 — Non-canonical core module disposition

- [ ] **M5.8** — Document in a commit the disposition of each non-canonical `src/core/`
  module: `diagnostics.py`, `excel_service.py`, `initialize.py`, `preferences.py`,
  `project.py`. For each: migrate to canonical, retain under deviation, or delete.

- [ ] **M5.9** — Implement the M5.8 disposition: migrate call sites and delete/retain
  accordingly.

- [ ] **M5.10** — Mark DEV-009 `resolution_status = resolved` in `docs/deviations.md`.

- [ ] **M5.11** — Document the cascade depth limit default value decision in
  `docs/CONSTITUTION.md §5.1` and in `docs/OPEN_ITEMS.md`:
  - Confirm the default value (`cascade_depth_limit = 5` per §4.5/TASKS) against §5.1.
  - Update OPEN_ITEMS "Cascade Depth Limit Default Value (Q5.5)" from `[ ]` to `[x]`
    with the resolved value.
  > Cross-reference: OPEN_ITEMS "5th Round — New Deferred Items" → "Cascade Depth
  > Limit Default Value (Q5.5)"; FN-2 (Ph1).

**Acceptance check**:
- [ ] `from src.core.heal import HealEvent, HealLog` imports without error
- [ ] `MaskEngine.on_cell_commit()` returns `[]` without raising (Ph1 passthrough)
- [ ] `MaskEngine` methods are fully typed; no `NotImplementedError`
- [ ] `Workbook.validate_consistency()` is the sole caller of `mask_engine.validate_consistency()`
- [ ] `App(QApplication).notify()` override uses `except BaseException:` (not `except Exception:`)
- [ ] OPEN_ITEMS "Cascade Depth Limit Default Value (Q5.5)" marked `[x]` with resolved value
- [ ] DEV-009 marked resolved in `docs/deviations.md`

---

## M6 — Auth Module Cleanup + Ph1 Stub

**Feature branch**: `feature/auth-stub`  
**Dependency**: M5 (core modules — SecurityError path through auth must use canonical exceptions).  
**Resolves**: DEV-010

- [ ] **M6.0** — Document the auth mechanism decision from OPEN_ITEMS:
  - OPEN_ITEMS "Auth & User Identification (Q5.4)" is `[ ]` — the decision of mechanism
    (username + Argon2id local hash) is already implied by §10 and the Ph1 stub, but
    the OPEN_ITEMS entry must be formally closed with a rationale comment.
  - Update the OPEN_ITEMS "Auth & User Identification (Q5.4)" entry from `[ ]` to `[x]`
    with note: "Decision: username + locally hashed password (Argon2id). Ph1 stub
    returns success; full Argon2id implementation is a Ph2 deliverable."
  > Cross-reference: OPEN_ITEMS "Architecture — Deferred Decisions" → "Auth & User
  > Identification (Q5.4)"; §10.

- [ ] **M6.1** — Commit a disposition decision for each of the 5 non-canonical
  `src/auth/` modules (`auth_manager.py`, `password_utils.py`, `profile_manager.py`,
  `session_manager.py`, `user_manager.py`):
  - Option A: Consolidate logic into `src/auth/__init__.py`
  - Option B: Retain under a formal constitution amendment (new `docs/deviations.md`
    entry with `open` status and rationale)
  - Option C: Remove if logic is superseded by the config/auth split (§7.1)

- [ ] **M6.2** — Implement the Ph1 `perform_mfa_if_enabled()` stub in
  `src/auth/__init__.py` per §5 / §10:
  - Inspects `mfa_secret` for the account; if `null` — returns success immediately
  - If `mfa_secret` is non-null — returns success (no-op at Ph1)
  - **Never** raises `NotImplementedError`
  - Full Google-style docstring with a note that Ph2 activates real MFA

- [ ] **M6.3** — Apply the M6.1 disposition decisions (migrate, add deviation, or delete).

- [ ] **M6.4** — Mark DEV-010 `resolution_status = resolved` in `docs/deviations.md`
  (or `open` with rationale if modules are retained under constitution amendment).

**Acceptance check**:
- [ ] `from src.auth import perform_mfa_if_enabled` works; calling it returns success without raising
- [ ] OPEN_ITEMS "Auth & User Identification (Q5.4)" marked `[x]` with resolution note
- [ ] Disposition decision is documented in a commit message or deviation entry
- [ ] DEV-010 updated in `docs/deviations.md`

---

## M7 — `src/services/`, `src/db/`, `src/validation/` Restructure

**Feature branch**: `feature/services-db-validation`  
**Dependency**: M5 (BackupService uses `centralized_file_operations.py` and canonical exceptions).  
**Resolves**: DEV-011, DEV-012, DEV-014

### M7 — `src/services/`

- [ ] **M7.1** — Implement `BackupService` class in `src/services/backup_service.py`:
  versioned backup management (§5); all file writes via `centralized_file_operations.py`.
  At minimum: `create_backup(source: Path, backup_dir: Path) -> Path` method.
  Full Google-style docstring with usage example required.

- [ ] **M7.2** — Document and implement disposition of the 4 non-canonical service
  modules (`excel_service.py`, `partner_service.py`, `service_container.py`,
  `workpackage_service.py`): migrate logic, retain under deviation, or delete.

- [ ] **M7.3** — Mark DEV-011 `resolution_status = resolved` in `docs/deviations.md`.

### M7 — `src/db/` migration (from `src/database/`)

- [ ] **M7.4** — Migrate any live call sites referencing `src/database/` or
  `src.database` to use `src/db/` instead. Confirm M2 stubs (`src/db/connection.py`,
  `src/db/schema.py`, `src/db/audit_repository.py`) are in place.

- [ ] **M7.5** — Delete `src/database/` directory (contains `db_manager.py`, `models.py`):
  ```
  git rm -r src/database/
  ```
  Verify no remaining imports of `src.database`.

- [ ] **M7.6** — Mark DEV-012 `resolution_status = resolved` in `docs/deviations.md`.

### M7 — `src/validation/` restructure (from `src/validation.py`)

- [ ] **M7.7** — Migrate all call sites importing from `src.validation` (flat module)
  to import from the appropriate sub-module (`src.validation.schema_validator`,
  `src.validation.input_validator`, or `src.validation.rules`).

- [ ] **M7.8** — Delete `src/validation.py`:
  ```
  git rm src/validation.py
  ```
  Verify no remaining imports of `src.validation` as a flat module.

- [ ] **M7.9** — Mark DEV-014 `resolution_status = resolved` in `docs/deviations.md`.

**Acceptance check**:
- [ ] `grep -r "src.database\|from database" src/` returns no matches
- [ ] `src/database/` directory no longer exists
- [ ] `grep -r "from src.validation import\|import src.validation$" src/` returns no matches for the flat-module form
- [ ] `src/validation.py` no longer exists; `src/validation/` directory exists with 3 modules
- [ ] `BackupService.create_backup()` callable and documented
- [ ] DEV-011, DEV-012, DEV-014 all marked resolved in `docs/deviations.md`

---

## M8 — Tkinter → PyQt6 Full Migration

**Feature branch**: `feature/pyqt6-migration`  
**Dependency**: M7 (all structural changes done; fewer call-site conflicts during migration).  
**Resolves**: DEV-001, DEV-002, DEV-003

> **Scope**: 40+ modules import Tkinter. Migrate one module at a time. Start with
> `src/main.py` (replaces root window), then `src/gui/main_window.py` (new canonical
> window), then handle remaining `src/gui/`, `src/handlers/`, `src/core/`, and utils.

- [ ] **M8.1** — Replace `src/main.py` with PyQt6 `QApplication` skeleton:
  - Import and instantiate `App` from `src/core/error.py` (not bare `QApplication`)
  - Install `sys.excepthook` crash handler
  - Call startup sequence (placeholder until M9)
  - Remove all `tkinter` imports from `src/main.py`

- [ ] **M8.2** — Remove `src/utils/window_positioning.py` (DEV-002):
  ```
  git rm src/utils/window_positioning.py
  ```
  Replace all call sites (`src/main.py`, `src/devtools.py`, any others) with Qt6 native
  geometry (`QScreen.availableGeometry()`, `QWidget.setGeometry()`).

- [ ] **M8.3** — Remove `src/gui/position_preferences.py` (DEV-003):
  ```
  git rm src/gui/position_preferences.py
  ```
  Replace call sites with the PyQt6 preferences dialog implementation.

- [ ] **M8.4** — Migrate `src/devtools.py` from Tkinter to PyQt6 widgets.

- [ ] **M8.5** — Remove `src/core/data_model.py` if it exists (`src/core/workbook.py`
  is the sole in-memory state owner per §5):
  ```
  git rm src/core/data_model.py
  ```

- [ ] **M8.6** — Migrate remaining Tkinter files in `src/gui/`:
  `batch_operations.py`, `dialogs.py`, `enhanced_preferences.py`, `menu.py`,
  `menu_setup.py`, `performance_monitor_gui.py`, `progress_dialog.py`,
  `theme_manager.py`, `window.py`, `window_manager.py`, `auth/` sub-package.
  For Tkinter-era modules that are entirely superseded by canonical PyQt6 modules
  (`main_window.py`, `template_editor.py`, `table_view.py`), delete rather than
  migrate if all call sites have been updated.

- [ ] **M8.7** — Migrate remaining Tkinter files in `src/handlers/`:
  `add_partner_handler.py`, `base_handler.py`, `edit_partner_handler.py`,
  `edit_workpackage_handler.py`, `p1_manager_handler.py`, `project_handler.py`, etc.

- [ ] **M8.8** — Migrate remaining files: `src/preferences.py`,
  `src/utils/dialog_utils.py`, `src/utils/error_handler.py`, and any other modules
  with Tkinter imports.

- [ ] **M8.9** — Verify zero Tkinter imports remain in the entire `src/` tree:
  ```
  grep -r "import tkinter\|from tkinter" src/
  ```
  Output must be empty.

- [ ] **M8.10** — Mark DEV-001, DEV-002, DEV-003 all `resolution_status = resolved`
  in `docs/deviations.md`.

**Acceptance check**:
- [ ] `grep -r "import tkinter\|from tkinter" src/` returns no output
- [ ] `src/utils/window_positioning.py` does not exist
- [ ] `src/gui/position_preferences.py` does not exist
- [ ] `src/main.py` instantiates `App` (the `QApplication` subclass from `src/core/error.py`)
- [ ] DEV-001, DEV-002, DEV-003 all marked resolved in `docs/deviations.md`

---

## M9 — Startup Sequence Implementation

**Feature branch**: `feature/startup-sequence`  
**Dependency**: M8 (PyQt6 migration complete — startup screen must use PyQt6, not Tkinter).  
**Resolves**: (partial DEV-004 — step 5 intentionally skipped as constitutionally required)

> **Design rule**: The startup screen must be implemented in a modern PyQt6 visual
> design. The Tkinter-era ASCII box-drawing format is **explicitly prohibited** (§9).

### M9 — Startup heal sequence (§8.4)

- [ ] **M9.1** — Implement Phase 1 of the startup heal sequence in `src/main.py`
  (pre-auth: runs before the username prompt, logs to `YYYY-MM-DD-system.log`).
  Phase 1 checks: template directory exists; `accounts.json` exists (SecurityError if
  not); `config/deprecation_policy.json` readable; `config/user.config.json` readable
  (or create minimal default if absent — §8.4 partial-repair).

- [ ] **M9.2** — Implement Phase 2 of the startup heal sequence (post-auth: runs after
  username collection, logs to `YYYY-MM-DD-<username>.log`).
  Phase 2 checks: per-user config file present; journal file rotation if needed;
  format per §8.3 JSONL.

### M9 — Startup checklist UI (§9)

- [ ] **M9.3** — Implement the PyQt6 startup checklist widget displaying each step
  with ✅/⚠️/❌ per step. Summary line required: displays total warnings and
  recoveries (e.g., *"Startup passed with 2 warnings and 2 recoveries."*).
  Supports verbose mode and silent mode (stored in `startup_verbose`; configurable).

- [ ] **M9.4** — Implement **Step 1**: Template file present check
  (`/app/templates/` contains at least one `.xlsx` file).

- [ ] **M9.5** — Implement **Step 2**: Template SHA-256 integrity check (§7.3).
  `PB_DEV_MODE=1` bypasses this step with an explicit ⚠️ bypass message.

- [ ] **M9.6** — Implement **Step 3**: Companion rules module (`<template_name>_rules.py`)
  loadable without import error.

- [ ] **M9.7** — Implement **Step 4**: Circular mask dependency check via
  `Workbook.startup_validate()` (route through `workbook.py` per §5.1 coordinator rule).

- [ ] **M9.8** — Implement **Step 5**: `ENABLE_STALE_LOCK_CHECK` feature-flag gate.
  - Step must be **present** in the startup checklist UI.
  - When `ENABLE_STALE_LOCK_CHECK` is falsy/absent: display **⚠️ INTENTIONALLY SKIPPED**.
  - In verbose mode: shown always. In silent mode: shown always (⚠️ is a warning, §9).
  - Verify `ENABLE_STALE_LOCK_CHECK` is defined in `docker-compose.yml` (set to `false`).

- [ ] **M9.9** — Implement **Step 6**: Username prompt embedded within the startup
  checklist screen (not a separate modal, per §9). Prompt appears after steps 1–5
  are evaluated. The username is collected here; no workbook is open at this point.

- [ ] **M9.10** — Implement **Step 7**: Application configuration files readable check
  (`user.config.json` and related files).

- [ ] **M9.11** — Implement **Step 8**: Cascade depth limit validation via
  `Workbook.startup_validate()`. Empty dependency graph trivially passes (§9).

### M9 — Greeting screen (§9)

- [ ] **M9.12** — Implement greeting screen with Welcome vs Welcome Back variant, driven
  by `onboarding_complete` key in `user.config.json` (absent = false = Welcome).
  Step progress indicator ("Step N of M") required; M is the greeting screen's own
  step count (not 8). Appears after the startup checklist.

- [ ] **M9.13** — Document the exact step sequences for both Welcome and Welcome Back
  variants in `docs/OPEN_ITEMS.md` (§9 mandate: must be documented before Ph1 gate).
  Update OPEN_ITEMS "Greeting Screen Welcome / Welcome Back Step Sequences (§9)"
  from `[ ]` to `[x]` once documented.
  > Cross-reference: OPEN_ITEMS "Ph1 Deliverables — Pending Creation" → "Greeting
  > Screen Welcome / Welcome Back Step Sequences (§9)".

- [ ] **M9.14** — Implement the Help menu with definitive content (§9.1 — gate blocker
  before Alpha release): replace the current placeholder Help text (Title: "Hub",
  Subheading: "Attention needed", Body: "Help menu") with the final content.
  The Help window must be a **non-modal, independent top-level pop-up** — not embedded
  in the main window. Content format and location are developer's choice; document
  the final location in OPEN_ITEMS.
  Update OPEN_ITEMS "Definitive Help Menu Content (§9.1)" from `[ ]` to `[x]`.
  > Cross-reference: OPEN_ITEMS "Ph1 Deliverables — Pending Creation" → "Definitive
  > Help Menu Content (§9.1) — Required Before Alpha Release".

**Acceptance check**:
- [ ] Startup checklist shows all 8 steps (✅/⚠️/❌)
- [ ] Step 5 displays **⚠️ INTENTIONALLY SKIPPED** when `ENABLE_STALE_LOCK_CHECK` is falsy
- [ ] `ENABLE_STALE_LOCK_CHECK` is present in `docker-compose.yml`
- [ ] Username collection is embedded within the startup checklist screen (not a modal)
- [ ] Summary line shows warning/recovery counts
- [ ] Greeting screen step sequences are documented in `docs/OPEN_ITEMS.md` (OPEN_ITEMS entry marked `[x]`)
- [ ] Help menu contains definitive content (non-modal top-level pop-up, no placeholder text)
- [ ] No `import tkinter` in any startup-related module

---

## M10 — PyQt6 Template Editor + File Open

**Feature branch**: `feature/template-editor-fileopen`  
**Dependency**: M9 (startup sequence must exist; template actions require an authenticated user).  
**Resolves**: DEV-013, DEV-015 (partial)

### M10 — Template editor

- [ ] **M10.1** — Implement `TemplateEditor(QDialog)` in `src/gui/template_editor.py`:
  - Column/header definition (add, edit, remove columns)
  - Data type assignment per column: string / number / date / boolean (§8.1 types)
  - Save template: `template_YYYY-MM-DD.xlsx` + `<template_name>_rules.py` companion
  - Template replacement: block if `.lock` files exist in `/app/workbooks/`
  - Archive previous template to `/app/templates/archive/` atomically before installing
  - Write `template_update.sentinel` after successful install
  - Orphan detection before install (§2.1)
  > Does **not** generate Python mask code — masks are authored separately in `_rules.py`.

### M10 — Table view (editable data table)

- [ ] **M10.2** — Implement `TableView(QTableWidget)` in `src/gui/table_view.py`:
  - In-cell editing on double-click or F2
  - Mask engine fires on Tab / Enter / arrow keys / mouse-click within app (§5.1)
  - Escape cancels edit; value restored; mask engine does **not** fire
  - Save button (Ctrl+S) implicitly commits in-progress edit before saving
  - Recent-change gradient highlighting: depth configurable via `change_highlight.depth`
    (default 3 distinct cells); most recent = full intensity, each prior fades (§9)

### M10 — File open sequence (§9.3)

- [ ] **M10.3** — Implement `Workbook.open()` with the authoritative file-open sequence:
  1. File picker restricted to `/app/workbooks/` (QFileDialog)
  2. Load into memory via openpyxl (**not** pandas — §4)
  3. Checksum evaluation (`ProjectBudgetinator!B2`) with re-baseline prompt
  4. Structural validation (§2.2a): sheet names, column headers, column order, types
  5. Auto-create `ProjectBudgetinator` sheet if absent (backup first, fail-abort if backup fails)
  6. Automatic backup via `BackupService` through `centralized_file_operations.py`
  7. Acquire `.lock` file (JSON: `locked_at`, `instance_uuid`, `username`)

- [ ] **M10.4** — Implement §2.2b mismatch dialog (`QDialog`): sheet-name diffs,
  missing/unexpected headers, column order errors, type mismatches. Buttons: **Review**
  and **Cancel**. Optional **Export JSON** button (exports to `rejected_files_reports/`).

- [ ] **M10.5** — Implement partner registry + WP scan on file open (§2.2a):
  - Partner sheets: regex `^P(\d+)\s`
  - WP scan: left-to-right positive integers stopping at `"Total"`, `"Sum"` (case-insensitive) or first non-integer
  - Cache in memory for session; clear on file close

### M10 — File menu dialog flows (§9.3)

- [ ] **M10.6** — Implement canonical file menu dialog flows:
  **Backup** (versioned backup dialog), **Clone** (source + destination; `.xlsx` only),
  **Compare** (2–3 files; comparison JSON to `logs/comparisons/`),
  **Create from Template** (multi-location picker),
  **Create from Scratch** (modal pre-warning; no re-openable file; `.xlsx` only),
  **Add/Edit/Delete Partner** (P-number + acronym; P1 undeletable; collision detection),
  **Add/Edit/Delete Work Package** ("Change to" target count; hard-block ≤0),
  **Restore** (newest-first list; pre-restore backup required)

- [ ] **M10.7** — Connect `MaskEngine.on_cell_commit()` to `TableView` cell-commit events:
  every Tab / Enter / arrow / mouse-click within app invokes `Workbook.validate_consistency()`
  via the single-coordinator contract (§5.1).

- [ ] **M10.8** — Mark DEV-013 `resolution_status = resolved` in `docs/deviations.md`.

**Acceptance check**:
- [ ] `TemplateEditor` saves a `.xlsx` + `_rules.py` pair; blocks if `.lock` files present
- [ ] `TableView` fires mask engine on Tab/Enter/arrow/click-within-app; Escape cancels without firing
- [ ] File open: structural mismatch triggers §2.2b dialog before any edits are permitted
- [ ] Automatic backup occurs before the file is opened for editing
- [ ] `.lock` file is created with `locked_at`, `instance_uuid`, `username` fields
- [ ] DEV-013 marked resolved in `docs/deviations.md`

---

## M11 — Ph1 Documentation Deliverables

**Feature branch**: `feature/ph1-docs`  
**Dependency**: M10 complete (error codes for error_codes.md are now stabilised from M3–M10 work).  
**Resolves**: DEV-015

- [ ] **M11.1** — Create `docs/default_template_spec.md` (§2.1 mandate):
  - Sheet names, column layout (header names, order), data types per column
  - At least one WP column; P1 (Coordinator) sheet structure
  - Must not contradict §2.1 or §2.2a sheet-matching rules
  - Minimal version acceptable; document status as "Ph1 initial version"

- [ ] **M11.2** — Create `docs/specs/` directory and `docs/specs/partner_wp_schema.json`
  (§2.3 mandate): JSON Schema for partner records and work-package records.
  At minimum: `partner_id`, `acronym`, `name` for partner; `wp_id`, `name`, `partner_ids`
  for work package. Must be normative (validators must reference this schema).

- [ ] **M11.3** — Verify and complete `docs/error_codes.md` (§6.5 mandate — file was
  initialised in M3.6; this step ensures it is complete after all implementation
  milestones M3–M10 are done):
  - Verify completeness by running:
    ```
    grep -r "ERR-[0-9]" src/ scripts/ | grep -oP "ERR-\d+" | sort -u
    ```
  - Every code found in the grep must have a corresponding registry entry.
  - Add any codes assigned during M4–M10 that are not yet registered.
  - Mark OPEN_ITEMS "docs/error_codes.md Registry (Q6.3)" `[x]` once verified complete.

- [ ] **M11.4** — Create `docs/template_packaging_guide.md` (§7.3 mandate):
  - Documents: the workbook checksum cell address (`ProjectBudgetinator!B2`)
  - How to repackage a template: compute SHA-256, write to `_TemplateMetadata!A1`,
    run `tools/package_template.py` (or equivalent manual step)
  - Archives old templates; names `template_update.sentinel` file usage

- [ ] **M11.5** — Create `requirements-build.txt` (§14.2 mandate):
  ```
  # Desktop packaging tools. Not installed in the Docker container.
  PyInstaller==6.14.1
  Briefcase==0.3.23
  ```
  Confirm exact versions are available on PyPI before committing. Annotate any
  GPLv3 packages with `# GPLv3 — internal use only` comment (§14.4).

- [ ] **M11.6** — Document and resolve (or formally defer) the onboarding flow design
  (OPEN_ITEMS "Onboarding Flow (Q3.1) — remaining details"):
  - Define the welcome screen → directory creation → first template selection sequence.
  - Define skip/defer behaviour (can the user postpone onboarding?).
  - Add an `onboarding` module reference to the `src/` architecture tree in §5
    (if a new module is needed) or document that it is handled within `main_window.py`.
  - Update OPEN_ITEMS "Onboarding Flow (Q3.1)" remaining `[ ]` to `[x]` once resolved,
    or create a new DEV entry if deferred.
  > Cross-reference: OPEN_ITEMS "Architecture — Deferred Decisions" → "Onboarding
  > Flow (Q3.1)".

- [ ] **M11.7** — Document and resolve (or formally defer) template rules authorship
  (OPEN_ITEMS "Template Rules — Who Creates Them? (Q3.2)"):
  - Confirm one of the three options: developer only, admin power-user tool, or
    declarative YAML/JSON config parsed at runtime.
  - Document the decision in §5 / §P-3 of the Constitution.
  - Update OPEN_ITEMS "Template Rules — Who Creates Them? (Q3.2)" from `[ ]` to `[x]`.
  > Cross-reference: OPEN_ITEMS "Architecture — Deferred Decisions" → "Template
  > Rules — Who Creates Them? (Q3.2)".

- [ ] **M11.8** — Document and resolve the template sentinel TTL and polling interval
  (OPEN_ITEMS "Template Sentinel TTL and Polling Interval (§2.1)"):
  - Set explicit numeric values (TTL in seconds, polling interval in seconds).
  - Update §2.1 of the Constitution with the resolved values.
  - Update OPEN_ITEMS entry from `[ ]` to `[x]` with the resolved values.
  > Cross-reference: OPEN_ITEMS "Deferred Decisions — Newly Tracked (2026-03-23)" →
  > "Template Sentinel TTL and Polling Interval (§2.1)".

- [ ] **M11.9** — Document the `scripts/init.py` status (§7.3 / §5 / FN-3 (Ph1)):
  - If `scripts/init.py` is implemented in Ph1: ensure it creates admin/dev accounts,
    host directories, and correct permissions; document it as a §7.3 deliverable.
  - If NOT implemented in Ph1: create a new `docs/deviations.md` entry recording
    the deferral (as required by FN-3). Update FN-3 status in TASKS_PH1 Fleeting Notes.
  > Cross-reference: OPEN_ITEMS "Architecture — Deferred Decisions" → "First-Run
  > CLI Setup Script (Q5.2 / Q7.3)"; FN-3 (Ph1).

- [ ] **M11.10** — Mark DEV-015 `resolution_status = resolved` in `docs/deviations.md`
  (all five absent files from DEV-015 description must exist: `docs/default_template_spec.md`,
  `docs/specs/partner_wp_schema.json`, `docs/template_packaging_guide.md`,
  `src/core/heal.py`, `requirements-build.txt`).

**Acceptance check**:
- [ ] `docs/default_template_spec.md` exists and does not contradict §2.1/§2.2a
- [ ] `docs/specs/partner_wp_schema.json` exists and is valid JSON Schema
- [ ] `docs/error_codes.md` complete; every `ERR-NNNN` code in the codebase has a registry entry
- [ ] `docs/template_packaging_guide.md` exists with checksum cell address documented
- [ ] `requirements-build.txt` exists with PyInstaller and Briefcase pinned
- [ ] Onboarding flow design resolved or formally deferred (OPEN_ITEMS updated)
- [ ] Template rules authorship decision documented in §5/§P-3 (OPEN_ITEMS updated)
- [ ] Template sentinel TTL and polling interval set and committed to Constitution §2.1
- [ ] `scripts/init.py` implemented or deferral deviation entry created (FN-3 resolved)
- [ ] DEV-015 marked resolved in `docs/deviations.md`

---

## M12 — Docker Hardening + Build Reproducibility

**Feature branch**: `feature/docker-hardening`  
**Dependency**: M10 (application must build and run; Docker test requires working code).  
**Resolves**: OPEN_ITEMS "Dockerfile Build Checksum Implementation (Q7.4)", "VNC Stack Decision (Q7.1)"

- [ ] **M12.1** — Verify the `Dockerfile` `FROM` line uses the `python:3.12-slim@sha256:<digest>`
  pin from M1.4. If the digest was not committed in M1, obtain and commit it now.

- [ ] **M12.2** — Add the build-time checksum validation step (§7.2):
  ```dockerfile
  ARG SRC_ARCHIVE_SHA256
  RUN test -n "${SRC_ARCHIVE_SHA256}" && \
      find src/ -type f | sort | sha256sum | grep -q "${SRC_ARCHIVE_SHA256}" || \
      echo "WARNING: SRC_ARCHIVE_SHA256 not provided; skipping source checksum verification"
  ```

- [ ] **M12.3** — Make and document the VNC stack decision (§7.1 OPEN_ITEM):
  choose between TigerVNC, x11vnc, or Xvfb+x11vnc. Add the chosen VNC server
  installation commands to the `Dockerfile`. Update the OPEN_ITEMS entry:
  "VNC Implementation Stack (Q7.1)" from `[ ]` to `[x]`.
  > Cross-reference: OPEN_ITEMS "5th Round — New Deferred Items" → "VNC Implementation
  > Stack (Q7.1)"; FN-1 (Ph1).

- [ ] **M12.4** — Verify `.dockerignore` explicitly excludes `src/devtools.py`
  so that the production image does not contain it.

- [ ] **M12.5** — Build and run the container end-to-end:
  ```
  docker compose up --build
  ```
  Confirm the application starts (PyQt6 window via VNC), step 5 is INTENTIONALLY
  SKIPPED, and there are no Python import errors.

- [ ] **M12.5b** — Implement the template packaging tool `tools/package_template.py`
  (§7.3 / OPEN_ITEMS "Template Packaging Q7.4/Q7.5"):
  - Computes SHA-256 of the template `.xlsx` file.
  - Writes the digest to `_TemplateMetadata!A1`.
  - Archives the previous template package to `/app/templates/archive/`.
  - Writes `template_update.sentinel`.
  - Use of this script is documented in `docs/template_packaging_guide.md` (M11.4).
  Update OPEN_ITEMS "Template Packaging (Q7.4/Q7.5)" and "Template Checksum vs
  Save-Cycle (Q7.5)" entries from `[ ]` to `[x]` once implemented and the
  save-cycle design is confirmed.
  > Cross-reference: OPEN_ITEMS "Docker Environment — Deferred" → "Template
  > Packaging (Q7.4/Q7.5)" and "Template Checksum vs Save-Cycle (Q7.5)".

- [ ] **M12.6** — Run the G-8 production import test **inside the Docker container**
  (no `devtools.py`): confirm every `src/` module imports without `ImportError`.
  ```
  docker compose run app python -c "
  import pkgutil, importlib, src
  for _, mod, _ in pkgutil.walk_packages(src.__path__, 'src.'):
      importlib.import_module(mod)
  print('All imports OK')
  "
  ```

**Acceptance check**:
- [ ] `Dockerfile` `FROM` line pins `python:3.12-slim` by SHA-256 digest
- [ ] VNC stack is installed in Dockerfile; decision documented in OPEN_ITEMS (entry marked `[x]`)
- [ ] `.dockerignore` lists `src/devtools.py` (or `devtools.py` under a path pattern)
- [ ] `docker compose up --build` completes without error
- [ ] `tools/package_template.py` exists and is documented in `docs/template_packaging_guide.md`
- [ ] OPEN_ITEMS "Template Packaging (Q7.4/Q7.5)" and "Template Checksum vs Save-Cycle (Q7.5)" marked `[x]`
- [ ] G-8 production import test passes: no `ImportError` from any `src/` module in production image

---

## M13 — Ph1 Gate Verification + Tag

**Feature branch**: `feature/ph1-gate`  
**Dependency**: All of M1 through M12 complete.  
**This is the final gate step.**

- [ ] **M13.1** — Run full static analysis in phase-gate mode:
  ```
  python run_static_analysis.py --phase-gate
  ```
  Must exit 0 with: mypy zero errors, flake8 zero errors, bandit zero HIGH and zero
  MEDIUM findings, pylint ≥ 9.0/10. Resolve all failures before proceeding.
  No suppressions without inline explanatory comments (§6.3).

- [ ] **M13.2** — Run test suite and verify 80% branch coverage across entire codebase:
  ```
  pytest --cov=src --cov-branch --cov-report=term-missing
  ```
  The `mask_engine.py` module must **individually** meet 80% branch coverage (§12).
  Key test files required:
  - `tests/core/test_mask_engine.py` — 80% branch coverage on the stub
  - `tests/core/test_workbook.py`
  - `tests/core/test_template.py`
  - `tests/core/test_heal.py`
  - `tests/validation/test_rules.py`
  - `tests/config/test_config_reader.py`
  - `tests/exceptions/test_exceptions.py`
  - `tests/integration/test_production_imports.py` — G-8 test (see M12.6)

- [ ] **M13.3** — Audit all `src/` and `scripts/init.py` (if it exists) for Google-style
  docstrings on every callable and class (including `__init__`, `@property`,
  `@staticmethod`, `@classmethod`). Module-level constants excluded. Test modules
  are exempt at Ph1. Use pylint's `C0114/C0115/C0116` output to find missing ones.

- [ ] **M13.4** — Verify `docs/error_codes.md` is complete:
  ```
  grep -r "ERR-[0-9]" src/ scripts/ | grep -oP "ERR-\d+" | sort -u
  ```
  Every code returned must exist in `docs/error_codes.md`.

- [ ] **M13.5** — Verify step 5 gate criteria:
  - Step 5 (`ENABLE_STALE_LOCK_CHECK`) appears in the startup checklist UI
  - Displays as **⚠️ INTENTIONALLY SKIPPED**
  - `ENABLE_STALE_LOCK_CHECK` is defined in `docker-compose.yml` (value: `false` or empty)

- [ ] **M13.5b** — Push `develop` branch to `origin/develop` before the `develop` →
  `master` merge:
  ```
  git push origin develop
  ```
  This is a one-way action — confirm before executing. Ensures all M1–M12 feature
  branch work is visible on the remote before the gate merge.

- [ ] **M13.5c** — Define the post-Ph1 formal self-review checklist (OPEN_ITEMS
  "Self-Review Process (Q6.1) — Post-Ph1"):
  - Draft a formal AI-assisted checklist to replace the free-form pre-Ph1 review.
  - Commit the checklist as `docs/review_checklist.md` (or amend §6.1 of the
    Constitution with the checklist inline).
  - Update OPEN_ITEMS "Self-Review Process (Q6.1)" post-Ph1 `[ ]` item to `[x]`.
  > Cross-reference: OPEN_ITEMS "Development Process — Partially Resolved" →
  > "Self-Review Process (Q6.1) — Post-Ph1".

- [ ] **M13.6** — Re-run all milestone acceptance checks (deviations summary):

  | DEV | Description | Expected status |
  |-----|-------------|-----------------|
  | DEV-001 | Tkinter migration | `resolved` |
  | DEV-002 | `window_positioning.py` removed | `resolved` |
  | DEV-003 | `position_preferences.py` removed | `resolved` |
  | DEV-004 | Stale lock detection | `open` (step 5 intentionally skipped — DEV-004 is NOT Ph1 gate blocker) |
  | DEV-005 | Exception hierarchy | `resolved` |
  | DEV-008 | `src/config/` structure | `resolved` |
  | DEV-009 | `src/core/` structure | `resolved` |
  | DEV-010 | `src/auth/` extra modules | `resolved` or `open` with documented rationale |
  | DEV-011 | `src/services/` structure | `resolved` |
  | DEV-012 | `src/database/` → `src/db/` | `resolved` |
  | DEV-013 | `src/gui/` canonical modules | `resolved` |
  | DEV-014 | `src/validation/` restructure | `resolved` |
  | DEV-015 | Ph1 deliverable documents | `resolved` |

- [ ] **M13.7** — Update `docs/IMPLEMENTATION_PLAN_PH1.md` gate criteria table: mark
  G-1 through G-8 all ✅ PASS.

- [ ] **M13.8** — Bump version to `0.1.0-alpha.2` via bumpver:
  ```
  python -m bumpver update --no-push --tag-num
  ```
  Verify both `src/version.py` (`__version__ = "0.1.0-alpha.2"`) and
  `pyproject.toml` (`version = "0.1.0-alpha.2"`) are updated.

- [ ] **M13.9** — Merge `feature/ph1-gate` into `develop` (§6.7 checklist in commit body):
  commit message body must include: `Reviewed: §6.7 checklist passed. G-1 through G-8 all verified.`

- [ ] **M13.10** — Merge `develop` into `master` (three-condition gate per §6.1):
  (a) `run_static_analysis.py --phase-gate` clean ✅
  (b) branch coverage ≥ 80% ✅
  (c) merge commit tagged `v0.1.0-alpha.2` ✅

- [ ] **M13.11** — Apply gate tag:
  ```
  git tag v0.1.0-alpha.2
  git push origin v0.1.0-alpha.2
  ```
  > Push is a one-way action — confirm before executing.

- [ ] **M13.12** — Update `docs/deviations.md` footer: set `Last updated` to today's date.

- [ ] **M13.13** — Update `docs/OPEN_ITEMS.md` footer: set `Last updated` to today's date;
  confirm all of the following Ph1-gate items are marked `[x]`:
  - "Python EOL Migration (Q4.1 / Q7.1)" ← M1.8
  - "Python Dependency Version Policy (Q4.3 / Q4.1)" ← M1.8
  - "docs/error_codes.md Registry (Q6.3)" ← M11.3
  - "docs/default_template_spec.md" ← M11.1
  - "Partner / Work-Package JSON Schema (§2.3)" ← M11.2
  - "HealEvent Class and `src/core/heal.py` (§8.4)" ← M5.1
  - "`requirements-build.txt` (§14.2)" ← M11.5
  - "Greeting Screen Welcome / Welcome Back Step Sequences (§9)" ← M9.13
  - "Definitive Help Menu Content (§9.1)" ← M9.14
  - "Cascade Depth Limit Default Value (Q5.5)" ← M5.11
  - "VNC Implementation Stack (Q7.1)" ← M12.3
  - "Template Packaging (Q7.4/Q7.5)" ← M12.5b
  - "Template Checksum vs Save-Cycle (Q7.5)" ← M12.5b
  - "Template Sentinel TTL and Polling Interval (§2.1)" ← M11.8
  - "Auth & User Identification (Q5.4)" ← M6.0
  - "Template Rules — Who Creates Them? (Q3.2)" ← M11.7
  - "Onboarding Flow (Q3.1) remaining details" ← M11.6
  - "Self-Review Process (Q6.1) Post-Ph1" ← M13.5c
  Items deferred to Ph2+ must have a corresponding new deviation or OPEN_ITEMS entry.

- [ ] **M13.14** — Update `docs/IMPLEMENTATION_PLAN_PH1.md` header `Plan status` to:
  `COMPLETE — Ph1 gate **PASSED** (v0.1.0-alpha.2 — <date>)`

**Acceptance check**:
- [ ] `git tag` shows `v0.1.0-alpha.2`
- [ ] `python run_static_analysis.py --phase-gate` exits 0
- [ ] `pytest --cov=src --cov-branch` reports ≥ 80% branch coverage
- [ ] All G-1 through G-8 criteria are PASS (verified in M13.7)
- [ ] `docs/deviations.md` and `docs/OPEN_ITEMS.md` footers are current
- [ ] All Ph1-level OPEN_ITEMS entries confirmed `[x]` (see M13.13 checklist above)
- [ ] `develop` pushed to `origin/develop` (M13.5b)
- [ ] Post-Ph1 self-review checklist committed (M13.5c)
- [ ] `src/version.py` contains `__version__ = "0.1.0-alpha.2"`

---

## Milestone Execution Order

```
M1  Python 3.12 migration
  └─► M2  Architecture scaffold (all §5 canonical stubs)
        ├─► M3  Exception hierarchy          ─┐
        └─► M4  Config modules               ─┤
                    └─► M5  Core modules      ─┤
                            ├─► M6  Auth      ─┤
                            └─► M7  Services + db + validation ─┤
                                        └─► M8  Tkinter → PyQt6 ─┤
                                                  └─► M9  Startup sequence ─┤
                                                            └─► M10  Template editor + file open ─┤
                                                                          ├─► M11  Documentation  ─┤
                                                                          └─► M12  Docker         ─┤
                                                                                        └─► M13  Gate verification + tag
```

M3 and M4 may run in parallel after M2.
M6 and M7 may run in parallel after M5.
M11 and M12 may run in parallel after M10.

---

## Deviations to Close at Ph1 Gate

| DEV | Description | Closed by |
|-----|-------------|-----------|
| DEV-001 | Tkinter used across source tree | M8 |
| DEV-002 | `src/utils/window_positioning.py` non-canonical | M8.2 |
| DEV-003 | `src/gui/position_preferences.py` non-canonical | M8.3 |
| DEV-005 | `src/exceptions/` structure mismatch | M3 |
| DEV-008 | `src/config/` non-canonical structure | M4 |
| DEV-009 | `src/core/` non-canonical structure | M5 |
| DEV-010 | `src/auth/` extra modules | M6 (resolved or formally elevated) |
| DEV-011 | `src/services/` non-canonical structure | M7 |
| DEV-012 | `src/database/` vs `src/db/` | M7 |
| DEV-013 | `src/gui/` missing canonical PyQt6 modules | M10 |
| DEV-014 | `src/validation/` absent as package | M7 |
| DEV-015 | Ph1 deliverable documents absent | M11 |

**DEV-004** (Stale lock detection) remains `open` at Ph1 gate — this is constitutionally correct.
Step 5 must be INTENTIONALLY SKIPPED at Ph1; DEV-004 is a pre-Beta blocker (§6.6), not a Ph1 gate blocker.

---

## Fleeting Notes

*(This section accumulates notes discovered during Ph1 execution. Add items as they arise.
Resolve or defer each before M13 gate.)*

| ID | Note | Discovered | Status |
|----|------|-----------|--------|
| FN-1 (Ph1) | VNC stack decision (Q7.1) must be made and committed by M12.3 — cross-reference M12.3, OPEN_ITEMS "VNC Implementation Stack (Q7.1)" | 2026-03-24 | Open |
| FN-2 (Ph1) | Cascade depth limit default value (5) — committed via `defaults.py` `cascade_depth_limit` key in M4.1; decision formally documented in M5.11 | 2026-03-24 | Open |
| FN-3 (Ph1) | `scripts/init.py` (first-run CLI setup) is a §7.3 mandate — implement in Ph1 OR log as a deviation (M11.9) | 2026-03-24 | Open |
| FN-4 (Ph1) | Help menu definitive content required before Alpha release (§9.1) — task M9.14; OPEN_ITEMS "Definitive Help Menu Content (§9.1)" | 2026-03-24 | Open |
| FN-5 (Ph1) | Heartbeat mechanism for instance registration liveness (§1/§6.6) — not a Ph1 gate criterion; track in OPEN_ITEMS; implement before activating DEV-004 stale-lock detection | 2026-03-24 | Open |
| FN-6 (Ph1) | `registered_email` in-app admin flow (§10) — UI location TBD; not a Ph1 gate criterion; must be resolved before calling §10 complete | 2026-03-24 | Open |
| FN-7 (Ph1) | CVE scanning tool (Trivy recommended) must be configured before Beta; not a Ph1 gate criterion; add to Ph2 OPEN_ITEMS after Ph1 gate | 2026-03-24 | Open |

---

*Last updated: 2026-03-24 (Ph0 gate passed; Ph1 work begins on `develop` branch)*  
*Governed by: `docs/CONSTITUTION.md` v0.1.0-alpha.1*  
*Source plan: `docs/IMPLEMENTATION_PLAN_PH1.md`*  
*Cross-referenced: `docs/deviations.md` (DEV-001 through DEV-015), `docs/OPEN_ITEMS.md` ("🔴 HIGH PRIORITY — Resolve Before Ph1 Gate", "Architecture Gaps — Identified 2026-03-23", "Ph1 Deliverables — Pending Creation", "5th Round — New Deferred Items", "Architecture — Deferred Decisions", "Docker Environment — Deferred", "Development Process — Partially Resolved")*

### OPEN_ITEMS Resolution Mapping

The table below maps each `[ ]` open item in `docs/OPEN_ITEMS.md` that must be resolved
**at or before the Ph1 gate** to the TASKS_PH1 task that resolves it.

| OPEN_ITEMS entry | Resolving task | Ph1 gate blocker? |
|---|---|---|
| Python EOL Migration (Q4.1 / Q7.1) | M1.8 | Yes — G-1 |
| Python Dependency Version Policy (Q4.3 / Q4.1) | M1.8 | Yes — G-1 |
| Tkinter → PyQt6 full migration | M8.1–M8.10 | Yes — G-3, G-8 |
| Remove `src/utils/window_positioning.py` | M8.2 | Yes — G-1 |
| Remove `src/gui/position_preferences.py` | M8.3 | Yes — G-1 |
| Remove `src/core/data_model.py` if present | M8.5 | Yes — G-1 |
| Dockerfile Build Checksum Implementation (Q7.4) | M12.2 | Yes — G-3 |
| Template Packaging (Q7.4 / Q7.5) | M12.5b | Yes — G-1 |
| Template Checksum vs Save-Cycle (Q7.5) | M12.5b | Yes — G-1 |
| Template Sentinel TTL and Polling Interval (§2.1) | M11.8 | Yes — G-1 |
| Default Template Specification (§2.1) | M11.1 | Yes — G-1, DEV-015 |
| Partner / Work-Package JSON Schema (§2.3) | M11.2 | Yes — G-1, DEV-015 |
| HealEvent Class `src/core/heal.py` (§8.4) | M5.1–M5.2 | Yes — G-1, DEV-015 |
| `requirements-build.txt` (§14.2) | M11.5 | Yes — G-1, DEV-015 |
| Greeting Screen step sequences (§9) | M9.13 | Yes — G-7 |
| Definitive Help Menu Content (§9.1) | M9.14 | Yes — Alpha blocker |
| `docs/error_codes.md` Registry (Q6.3) | M3.6 (init) + M11.3 (verify) | Yes — G-6 |
| Cascade Depth Limit Default Value (Q5.5) | M5.11 | Yes — G-1 |
| Auth & User Identification (Q5.4) | M6.0 | Yes — G-1 |
| VNC Implementation Stack (Q7.1) | M12.3 | Yes — G-3 |
| Template Rules — Who Creates Them? (Q3.2) | M11.7 | Yes — G-1, §2.1 |
| Onboarding Flow (Q3.1) remaining details | M11.6 | Yes — G-1 |
| Self-Review Process (Q6.1) Post-Ph1 | M13.5c | Yes — Ph1 gate deliverable |
| Technology Stack Table — Latest vs Pinned (Q4.1) | M1.5 (re-pin) + Constitution update | Yes — G-1 |
| Heartbeat mechanism for instance liveness (§1/§6.6) | FN-5 (Ph1) — not a Ph1 gate blocker | No — Ph2+ |
| `registered_email` in-app admin flow (§10) | FN-6 (Ph1) — not a Ph1 gate blocker | No — Ph2+ |
| CVE Scanning Tool — TBD | FN-7 (Ph1) — before Beta | No — Pre-Beta |
| Admin vs Dev Account Permissions (Q8.3) | FN — not a Ph1 gate blocker | No — Ph2 |
| MFA / Token Authentication (Q10.1) | FN — not a Ph1 gate blocker | No — Ph3 |
| Performance Benchmarks (§12) | FN — Ph2 gate criterion | No — Ph2 gate |
| GDPR Checklist Document (§12) | FN — Ph3 deliverable | No — Ph3 |
| Ph2 Sub-Phase Breakdown (§12) | After Ph1 gate tag | No — Ph1/Ph2 boundary |
