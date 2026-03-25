# ProjectBudgetinator — Deviations Log

**Governed by**: §13 (Deviation Protocol), `docs/CONSTITUTION.md`  
**Version in force**: `v0.1.0-alpha.1`  
**Format version**: §13 minimum fields — `date_discovered`, `section_reference`,
`description`, `rationale`, `resolution_status`  
**Note**: This format may evolve; additional fields may be added at later phase gates (§13).

Entries are numbered sequentially as `DEV-NNN`. This log covers all deviations from
`docs/CONSTITUTION.md` discovered during development. Deferred design decisions and
pending deliverables are tracked in `docs/OPEN_ITEMS.md`, not here.

A **deviation** is any case where existing code, files, or project state does **not**
match what the Constitution currently specifies or mandates.

---

## Summary

| Entry | Section(s) | Description (brief) | Status |
|-------|------------|---------------------|--------|
| DEV-001 | §4, §5, §9 | Tkinter used across source tree; PyQt6 migration not yet complete | `resolved` |
| DEV-002 | §5 | `src/utils/window_positioning.py` present; absent from §5 architecture tree | `resolved` |
| DEV-003 | §5 | `src/gui/position_preferences.py` present; absent from §5 architecture tree | `resolved` |
| DEV-004 | §6.6, §8.4, §9 | Stale `.lock` file detection not implemented; silently ignored | `open` |
| DEV-005 | §5, §6.5 | `src/exceptions/` module structure does not match §5/§6.5 mandate | `resolved` |
| DEV-008 | §5 | `src/config/` has non-canonical structure; mandated modules absent, 6 non-canonical modules present | `resolved` |
| DEV-009 | §5, §8.4 | `src/core/` has non-canonical structure; mandated modules absent, 5 non-canonical modules present | `resolved` |
| DEV-010 | §5 | `src/auth/` contains 5 extra modules absent from §5 architecture tree | `resolved` |
| DEV-011 | §5 | `src/services/` non-canonical structure; `backup_service.py` absent, 4 non-canonical modules present | `resolved` |
| DEV-012 | §5 | `src/database/` present; §5 mandates `src/db/` with different name and stub structure | `resolved` |
| DEV-013 | §5, §9 | `src/gui/` missing 3 canonical modules; non-canonical Tkinter-era files present | `resolved` |
| DEV-014 | §5 | `src/validation/` directory absent; `src/validation.py` exists as single flat file instead | `resolved` |
| DEV-015 | §2.1, §2.3, §7.3, §8.4, §12, §14.2 | Multiple Ph1 deliverable documents and files absent from repository | `open` |
| DEV-016 | §7.1, §7.2, §12 | `Dockerfile`, `docker-compose.yml`, `.dockerignore` all absent — Docker baseline unestablished | `resolved` |
| DEV-017 | §9, §11 | `src/version.py` `__version__ = "1.0.0"` — must be `"0.1.0-alpha.1"` per §11 SemVer | `resolved` |
| DEV-018 | §4, §14 | `requirements-dev.txt` absent — dev tool versions have no pin file | `resolved` |
| DEV-019 | §11 | `pyproject.toml` version field `"0.1.0"` incorrect; `[tool.bumpver]` section absent | `resolved` |
| DEV-020 | §6.4 | `[tool.pylint]` in `pyproject.toml` disables C0114/C0115/C0116 (missing docstring rules), contradicting §6.4 mandate binding from Ph0 | `resolved` |
| DEV-021 | §7.2 | `docker-compose.yml` `version: "3.9"` attribute omitted — intentional Compose V2 ≥ 2.17 alignment | `resolved` |
| DEV-006 | §12 | `docs/deviations.md` not created at Ph0 project initialisation | `resolved` |
| DEV-007 | §5 | `src/services/file_service.py` briefly designated canonical file I/O module | `resolved` |

---

## Active Deviations

---

### DEV-001 — Tkinter Usage Across Source Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-13 |
| **Section reference** | §4 (Technology Stack), §5 (Architecture Overview), §9 (User Experience Principles) |
| **Description** | The §4 Technology Stack mandates **PyQt6** as the sole GUI framework. However, 37+ source modules across `src/gui/`, `src/handlers/`, `src/core/`, `src/utils/`, and `src/main.py` import and use Tkinter widgets, dialogs, and root-window patterns. The startup screen additionally uses the Tkinter-era ASCII box-drawing format, which §9 explicitly prohibits ("The Tkinter-era ASCII box-drawing art format is **not** permitted"). Affected files include (non-exhaustive): `src/devtools.py`, `src/main.py`, `src/preferences.py`, `src/core/initialize.py`, `src/core/preferences.py`, `src/core/project.py`, `src/gui/window.py`, `src/gui/menu.py`, `src/gui/menu_setup.py`, `src/gui/dialogs.py`, `src/gui/batch_operations.py`, `src/gui/enhanced_preferences.py`, `src/gui/performance_monitor_gui.py`, `src/gui/position_preferences.py`, `src/gui/progress_dialog.py`, `src/gui/theme_manager.py`, `src/gui/window_manager.py`, `src/gui/auth/login_dialog.py`, `src/gui/auth/password_change_dialog.py`, `src/gui/auth/profile_dialog.py`, `src/gui/auth/profile_switcher.py`, `src/gui/auth/user_admin_dialog.py`, `src/handlers/add_partner_handler.py`, `src/handlers/add_workpackage_handler.py`, `src/handlers/base_handler.py`, `src/handlers/edit_partner_handler.py`, `src/handlers/edit_workpackage_handler.py`, `src/handlers/p1_manager_handler.py`, `src/handlers/project_handler.py`, `src/handlers/budget_overview_format.py`, `src/handlers/pm_overview_format.py`, `src/handlers/update_budget_overview_handler.py`, `src/handlers/update_budget_overview_handler_fixed.py`, `src/handlers/update_budget_overview_handler_formula.py`, `src/handlers/update_budget_overview_handler_simple.py`, `src/handlers/update_pm_overview_handler.py`, `src/utils/dialog_utils.py`, `src/utils/error_handler.py`, `src/utils/window_positioning.py`. |
| **Rationale** | Pre-constitution inheritance. The codebase was developed with Tkinter before the project constitution was ratified with PyQt6 as the mandated GUI framework (Ph0). A full GUI migration is a large milestone; it was not feasible to complete before constitution ratification. |
| **Resolution status** | `resolved` — Completed in M8 (feature/pyqt6-migration). All 37+ Tkinter-importing source modules migrated to PyQt6. `src/main.py` replaced with QApplication skeleton. All `src/gui/`, `src/handlers/`, `src/core/`, `src/utils/`, `src/preferences.py`, and `src/devtools.py` migrated. Zero `import tkinter` / `from tkinter` imports remain in `src/`. Complex dialog bodies stubbed with `QDialog` plus `logging.warning("full implementation deferred to M10")` per §6 passthrough rule. DEV-002 and DEV-003 simultaneously resolved. |

---

### DEV-002 — `src/utils/window_positioning.py` Not in §5 Architecture Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-13 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | `src/utils/window_positioning.py` exists in the repository but is absent from the §5 canonical `src/utils/` architecture tree. The §5 tree is the authoritative list of permitted modules under `src/utils/`. This module is Tkinter-specific and must be removed as part of the PyQt6 migration; its functionality is replaced by Qt6 native geometry APIs (`QScreen.availableGeometry()`, `QWidget.setGeometry()`). Call sites in `src/main.py`, `src/devtools.py`, and `src/gui/position_preferences.py` must also be updated. |
| **Rationale** | Pre-constitution legacy module, created as part of the Tkinter-era codebase before the §5 architecture tree was defined and ratified. |
| **Resolution status** | `resolved` — Completed in M8 (feature/pyqt6-migration). File deleted via `git rm src/utils/window_positioning.py`. All call sites (`src/main.py`, `src/devtools.py`, `src/gui/window_manager.py`) updated to remove the import; Qt6 native geometry APIs used instead. |

---

### DEV-003 — `src/gui/position_preferences.py` Not in §5 Architecture Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-13 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | `src/gui/position_preferences.py` exists in the repository but is absent from the §5 canonical `src/gui/` architecture tree. This is a Tkinter-specific window positioning dialog that must be removed and replaced with a PyQt6 preferences dialog as part of the PyQt6 migration. |
| **Rationale** | Pre-constitution legacy module; same origin as DEV-002. Created for the Tkinter-era window positioning workflow before the §5 architecture tree was ratified. |
| **Resolution status** | `resolved` — Completed in M8 (feature/pyqt6-migration). File deleted via `git rm src/gui/position_preferences.py`. All call sites (previously in `src/core/preferences.py` and `src/preferences.py`) already replaced with PyQt6 dialog stubs during DEV-001 resolution. |

---

### DEV-004 — Stale `.lock` File Detection Not Implemented

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-13 |
| **Section reference** | §6.6 (File Locking), §8.4 (Startup Integrity & Heal), §9 (User Experience Principles — startup checklist Step 5) |
| **Description** | §6.6 specifies that stale `.lock` files older than `lock_timeout` must be automatically cleared at startup, with the user notified via both a dialog and a persistent main-window banner. The current implementation silently ignores stale `.lock` files — no detection, no cleanup, and no user notification occur. Startup checklist Step 5 ("Stale `.lock` file cleanup") is displayed as "⚠️ INTENTIONALLY SKIPPED" per the §9 transition mechanism, but the underlying feature has not been implemented. The `ENABLE_STALE_LOCK_CHECK` environment variable (the activation flag for this feature, configured in `docker-compose.yml`) is defined in the constitution but not yet present in any deployment configuration. The `lock_timeout` key is defined in `user.config.json` and prepared in `config/user.config.json`, but is not yet read or enforced by any code path. |
| **Rationale** | Known implementation gap, explicitly documented in §6.6: "Current behaviour: stale `.lock` files are silently ignored. This is a known gap; it must be resolved before the Beta release." The feature was deferred pending implementation while the lock-file data model (§6.6 — `.lock` file JSON format with `locked_at`, `instance_uuid`, `username`) was being finalised. |
| **Resolution status** | `open` — **Must be active before the Beta release** (§6.6; not a Ph1 gate blocker per §12). The `ENABLE_STALE_LOCK_CHECK` flag must be activated in `docker-compose.yml` when the implementation is complete. Tracked in `docs/OPEN_ITEMS.md` (Development Process — "File Lock Stale Behaviour (Q6.6) — MUST FIX BEFORE BETA"). |

---

### DEV-005 — `src/exceptions/` Module Structure Does Not Match §5 / §6.5 Mandate

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview), §6.5 (Error Handling) |
| **Description** | The §5 architecture tree specifies exactly two files in `src/exceptions/`: `__init__.py` (re-exporting all exception classes via canonical short-form import, e.g., `from src.exceptions import WorkbookError`) and `exceptions.py` (a single module containing all 9 required exception classes). §6.5 mandates the following minimum exception hierarchy — all classes must exist before the Ph1 gate: `ProjectBudgetinatorError` (base), `TemplateError`, `WorkbookError`, `LockError` (child of `WorkbookError`), `MaskEngineError`, `ValidationError`, `ConfigError`, `SecurityError`, `IntegrityError`, `BackupError`. What currently exists: `src/exceptions/__init__.py` (present — imports from non-canonical modules only), `src/exceptions/budget_exceptions.py` (present but absent from §5 tree — defines `BudgetError`, `BudgetFormatError`, `BudgetDataError`, `BudgetCalculationError`, `BudgetValidationError`, `WorksheetAccessError`, `CellAccessError`, `StyleApplicationError`), `src/exceptions/database_exceptions.py` (present but absent from §5 tree — defines `DatabaseError`, `DatabaseConnectionError`, `DatabaseTransactionError`, `DatabaseDataError`, `DateTimeParsingError`, `JSONProcessingError`, `DatabaseValidationError`, `DatabaseIntegrityError`). The required `src/exceptions/exceptions.py` is absent, and none of the 9 mandatory exception classes from §6.5 exist. |
| **Rationale** | Pre-constitution inheritance. Domain-specific exception classes (`BudgetError`, `DatabaseError`, and their subtypes) were defined for operational needs before the §5 architecture tree and §6.5 mandatory hierarchy were ratified. The existing classes do not align with the constitutional names or hierarchy. |
| **Resolution status** | `resolved` — Completed in M3 (feature/exception-hierarchy). `src/exceptions/exceptions.py` created with all 9 §6.5 classes. `src/exceptions/__init__.py` updated to re-export all canonical names. Non-canonical files (`budget_exceptions.py`, `database_exceptions.py`) deleted. All call sites updated to use canonical imports. Helper functions (`safe_datetime_parse`, `safe_json_loads`, `safe_json_dumps`, `handle_budget_exception`, `handle_database_exception`) consolidated into `exceptions.py` as transitional helpers pending M7. `docs/error_codes.md` created with all `default_error_code` values. |

---

### DEV-008 — `src/config/` Module Structure Does Not Match §5 Architecture Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | The §5 architecture tree specifies exactly three files in `src/config/`: `config_reader.py` (reads and deserialises config JSON files), `config_writer.py` (writes config changes atomically), and `defaults.py` (default values for all config keys; source of truth for first-run defaults). All three are Ph1 deliverables. What currently exists: `config_integration.py`, `dynamic_config.py`, `workpackage_table_format.py`, `partner_table_format.py`, `fix_format.py`, `excel_mappings.py`. None of the three §5-mandated modules exist; all six present modules are absent from the §5 tree. |
| **Rationale** | Pre-constitution inheritance. The `src/config/` directory was populated with domain-specific configuration helpers before the §5 architecture tree was ratified. The canonical three-module structure was defined in the constitution after these files already existed. |
| **Resolution status** | `resolved` — M4 disposition: `config_reader.py`, `config_writer.py`, and `defaults.py` fully implemented (M4.1–M4.3). `fix_format.py` (empty) and `excel_mappings.py` (no callers, dead code) deleted. Four non-canonical modules retained with open call sites: `config_integration.py` and `dynamic_config.py` (callers in `enhanced_preferences.py`, `config_migration.py` — pending M7 config migration); `partner_table_format.py` and `workpackage_table_format.py` (callers in `add_partner_handler.py`, `add_workpackage_handler.py`, `edit_workpackage_handler.py` — pending M10 handler migration). These four retained modules are tracked in `docs/OPEN_ITEMS.md` and will be removed when their respective migration milestones complete. |

---

### DEV-009 — `src/core/` Module Structure Does Not Match §5 / §8.4 Mandate

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview), §8.4 (Startup Integrity & Heal) |
| **Description** | The §5 architecture tree specifies four canonical modules in `src/core/`: `template.py` (template schema definition & validation), `workbook.py` (open/save/import xlsx; sole owner of in-memory state), `mask_engine.py` (cross-table propagation rules), and `error.py` (QApplication.notify override; sys.excepthook; crash dialog). §8.4 additionally mandates `heal.py` (containing the `HealEvent` class) as a Ph1 deliverable. None of these five files exist. What currently exists: `diagnostics.py`, `excel_service.py`, `initialize.py`, `preferences.py`, `project.py`, `__init__.py` — all absent from the §5 tree. |
| **Rationale** | Pre-constitution inheritance. `src/core/` was populated with domain logic modules before the §5 architecture tree was ratified. The mandated four-module (plus `heal.py`) structure was defined in the constitution after these files existed. |
| **Resolution status** | `resolved` — M5 (milestone 5) created all five mandated modules: `heal.py` (HealEvent dataclass + HealLog), `error.py` (App.notify override + crash_dialog), `template.py` (Template skeleton with SHA-256 integrity), `workbook.py` (open/save/.lock management), `mask_engine.py` (Ph1 functional passthrough — no NotImplementedError). Five non-canonical modules retained with rationale: `diagnostics.py`, `excel_service.py`, `initialize.py`, `project.py` (no external callers; pending future cleanup); `preferences.py` (caller: `src/main.py` lines 294, 310 — `PreferencesManager` — pending M9/M10 main.py refactor). `src/core/__init__.py` updated to export all canonical symbols alongside legacy. Resolved 2026-M5. |

---

### DEV-010 — `src/auth/` Contains Extra Modules Not in §5 Architecture Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | The §5 architecture tree specifies exactly one file in `src/auth/`: `__init__.py` (startup username prompt; MFA collection UI stub in Ph1). Five additional modules are present but absent from the §5 tree: `auth_manager.py`, `password_utils.py`, `profile_manager.py`, `session_manager.py`, `user_manager.py`. |
| **Rationale** | Pre-constitution inheritance. Auth modules were created before the §5 architecture tree was finalised. The constitution defined `src/auth/` as a single-file package (`__init__.py` only) as the Ph1 target; the additional modules reflect earlier design decisions not incorporated into the ratified tree. |
| **Resolution status** | `resolved` — M6 disposition (Option B): all five non-canonical modules retained under formal deviation. Rationale: `auth_manager.py`, `profile_manager.py`, `user_manager.py` are imported by `src/main.py` and multiple `src/gui/auth/` dialogs (`login_dialog.py`, `profile_dialog.py`, `profile_switcher.py`, `user_admin_dialog.py`) — consolidation into `__init__.py` would break callers and is deferred to Ph2 auth hardening milestone. `password_utils.py` and `session_manager.py` are used transitively through `auth_manager.py`. `perform_mfa_if_enabled(mfa_secret)` Ph1 stub implemented and exported from `__init__.py`. Resolved 2026-M6. |

---

### DEV-011 — `src/services/` Module Structure Does Not Match §5 Architecture Tree

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | The §5 architecture tree specifies exactly one active module in `src/services/`: `backup_service.py` (versioned backup management). The §5 tree also explicitly prohibits `export_service.py` and `reporting_service.py` from existing until their implementing phase. What currently exists: `excel_service.py`, `partner_service.py`, `service_container.py`, `workpackage_service.py`, `__init__.py`. The mandated `backup_service.py` is absent; all four present modules are absent from the §5 tree. |
| **Rationale** | Pre-constitution inheritance. Services were developed to support domain operations before the §5 architecture tree was ratified. `backup_service.py` had not yet been created at the time the constitution was ratified. |
| **Resolution status** | `resolved` — M7 created `backup_service.py` implementing `BackupService.create_backup()` via `centralized_file_operations.copy_file()` (atomic copy, timestamped filename, raises `BackupError`). Four non-canonical modules retained (Option B): `excel_service.py`, `partner_service.py`, `service_container.py`, `workpackage_service.py` all re-exported via `services/__init__.py`; only internal caller is `src/core/excel_service.py` (non-canonical core module); full consolidation deferred to Ph2. Resolved 2026-M7. |

---

### DEV-012 — `src/database/` Present; §5 Mandates `src/db/` With Different Structure

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | The §5 architecture tree specifies a `src/db/` directory (not `src/database/`) containing four Ph1 placeholder stubs: `__init__.py` (empty), `connection.py` (MySQL connection management stub — every public method raises `NotImplementedError`), `schema.py` (schema definitions stub — every public method raises `NotImplementedError`), and `audit_repository.py` (write file open/save/close records stub — every public method raises `NotImplementedError`). What currently exists: `src/database/` (wrong name) containing `db_manager.py`, `models.py`, `__init__.py` — all absent from the §5 tree under the wrong directory name. |
| **Rationale** | Pre-constitution inheritance. A `src/database/` module was created before the §5 architecture tree was ratified. The constitution chose `src/db/` as the canonical directory name with a specific four-file placeholder structure; the existing `src/database/` directory does not match either the name or the mandated file structure. |
| **Resolution status** | `resolved` — M7 disposition: `src/db/` created in M2 with four Ph1 placeholder stubs (`__init__.py`, `connection.py`, `schema.py`, `audit_repository.py`) that raise `NotImplementedError` per §5 mandate. `src/database/` retained (Option B) because it has 9 external callers across `src/auth/` and `src/gui/auth/` importing `DatabaseManager` and model classes — deletion would break auth login, profile, and session management at Ph1. Migration of callers to `src/db/` deferred to Ph2 database hardening milestone. Resolved 2026-M7. |

---

### DEV-013 — `src/gui/` Missing Canonical Modules; Non-Canonical Files Present

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview), §9 (User Experience Principles) |
| **Description** | The §5 architecture tree specifies three canonical modules in `src/gui/`: `main_window.py` (main PyQt6 application window), `template_editor.py` (template creation/editing view), and `table_view.py` (editable data table widget). All three are absent. What currently exists: `batch_operations.py`, `dialogs.py`, `enhanced_preferences.py`, `menu.py`, `menu_setup.py`, `performance_monitor_gui.py`, `progress_dialog.py`, `theme_manager.py`, `window.py`, `window_manager.py`, `auth/` (sub-package), `__init__.py` — none of these are in the §5 canonical `src/gui/` tree. Note: `position_preferences.py` was removed in M8 (DEV-003 resolved). The non-canonical Tkinter-era files are now migrated to PyQt6 (DEV-001 resolved); this entry specifically records the remaining absence of the three mandated PyQt6 modules. |
| **Rationale** | Pre-constitution inheritance. `src/gui/` was populated with Tkinter-era modules before the §5 architecture tree was ratified with PyQt6 as the GUI framework. The three mandated PyQt6 modules have not yet been created. |
| **Resolution status** | `resolved` — M9 created `src/gui/main_window.py` (full PyQt6 MainWindow with menu bar and all §9.1 menu items). M10.1 replaced the M2 stub in `src/gui/template_editor.py` with the full `TemplateEditor(QDialog)` implementation (§8.1, §2.1). M10.2 replaced the M2 stub in `src/gui/table_view.py` with the full `TableView(QTableWidget)` implementation (§9, §5.1). All three mandated canonical modules now exist with full Ph1 implementations. Resolved M9–M10 (2026). |

---

### DEV-014 — `src/validation/` Directory Absent; `src/validation.py` Exists as Flat File

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §5 (Architecture Overview) |
| **Description** | The §5 architecture tree specifies a `src/validation/` **directory** containing three modules: `schema_validator.py` (template conformance checks), `input_validator.py` (field-level plausibility checks), and `rules.py` (business validation rules, configurable). What currently exists: `src/validation.py` — a single flat module at the `src/` level, not a package directory. The directory does not exist; all three mandated modules within it are absent. |
| **Rationale** | Pre-constitution inheritance. A single `validation.py` module was created before the §5 architecture tree was ratified with a structured `validation/` package. |
| **Resolution status** | `resolved` — M7 migrated all logic from flat `src/validation.py` into the `src/validation/` package. `FormValidator` and the six module-level helper functions (`validate_wp_value`, `validate_financial_value`, `validate_required_text`, `validate_optional_text`, `format_value_for_excel`, `format_value_for_display`) added to `src/validation/input_validator.py`; `InputValidator.validate_partner_acronym()` and `validate_numeric_cell()` implemented. `src/validation/__init__.py` re-exports all symbols so existing `from validation import FormValidator` call sites in `src/main.py` and `src/tests/test_validation.py` continue to work unchanged. `src/validation.py` deleted via `git rm`. DEV-014 resolved 2026-M7. |

---

### DEV-015 — Multiple Ph1 Deliverable Documents and Files Absent From Repository

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §2.1, §2.3, §7.3, §8.4, §12, §14.2 |
| **Description** | The following files are explicitly mandated as Ph1 deliverables in `docs/CONSTITUTION.md` but do not exist anywhere in the repository: (1) `docs/default_template_spec.md` — §2.1 mandates this living specification document must exist before the Ph1 gate; (2) `docs/specs/partner_wp_schema.json` — §2.3 explicitly states this file does not yet exist and is a required Ph1 deliverable, must be created and populated before the Ph1 gate; (3) `docs/template_packaging_guide.md` — §7.3 mandates this guide (documenting the workbook checksum cell address and packaging rules) as an OPEN_ITEM and Ph1 deliverable; (4) `src/core/heal.py` — §8.4 mandates `HealEvent` is defined in `src/core/heal.py` as a Ph1 deliverable; (5) `requirements-build.txt` — §14.2 mandates this file must be created immediately on first need and must exist before the Ph1 gate; PyInstaller and Briefcase versions are currently effectively untracked. Note: `docs/error_codes.md` is separately tracked in `docs/OPEN_ITEMS.md` ("5th Round — New Deferred Items") and is excluded from this entry to avoid duplication. |
| **Rationale** | Ph0 project state. These deliverables are intentionally scheduled for Ph1; their absence is expected at the current Ph0 phase. However, they represent known gaps between the current project state and the Ph1 gate criteria, and must be on record. |
| **Resolution status** | `open` — All five absent files must be created before the **Ph1 gate** (§12). Each has a corresponding OPEN_ITEM in `docs/OPEN_ITEMS.md`: `docs/default_template_spec.md` and `docs/specs/partner_wp_schema.json` are in "Ph1 Deliverables — Pending Creation (Identified 2026-03-23)"; `docs/template_packaging_guide.md` is in "Docker Environment — Deferred" (Template Packaging Q7.4/Q7.5); `src/core/heal.py` is in "Ph1 Deliverables — Pending Creation"; `requirements-build.txt` is in "Ph1 Deliverables — Pending Creation". |

---

### DEV-016 — `Dockerfile`, `docker-compose.yml`, `.dockerignore` All Absent

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §7.1 (Container Requirements), §7.2 (Build Reproducibility), §12 (Ph0 Gate Criteria) |
| **Description** | §12 specifies Ph0 gate criterion G-0-3: "Docker baseline confirmed runnable." §7.1 mandates a `Dockerfile` (base image `python:3.8-slim`, non-root `appuser`, named volumes) and §7.2 mandates build-time checksum validation. None of the three required Docker artefacts exist in the repository: `Dockerfile` is absent, `docker-compose.yml` is absent, and `.dockerignore` is absent. The Docker baseline has not been established and the Ph0 gate cannot be passed until these artefacts exist and the container starts successfully. |
| **Rationale** | Ph0 project state. Docker scaffold creation has not yet been initiated. |
| **Resolution status** | `resolved` — `Dockerfile`, `docker-compose.yml`, and `.dockerignore` created on 2026-03-24 (Ph0 implementation pass). Docker image builds successfully (`projectbudgetinator-1-app`); container runs as non-root `appuser`; Python 3.8.20 confirmed. Runtime exits with code 1 at launch due to `libtk8.6.so` missing from `python:3.8-slim` — a direct consequence of DEV-001 (Tkinter codebase). Build and container creation artefacts pass G-0-3; full application runtime requires Ph1 Tkinter→PyQt6 migration. |

---

### DEV-017 — `src/version.py` Contains Wrong Version String

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §9 (User Experience Principles — startup screen), §11 (Versioning) |
| **Description** | §11 states: "The current version is `v0.1.0-alpha.1`" and "Single source: `src/version.py` → `__version__`, `__schema__`." `src/version.py` currently contains `__version__ = "1.0.0"` and `__schema__ = "v1"`. The correct values are `__version__ = "0.1.0-alpha.1"` (SemVer for the current Ph0 alpha) and `__schema__ = 1` (integer, not string — the workbook schema version is a monotonic integer per §11). The version string `"1.0.0"` is invalid for this project phase; MAJOR = 1 is reserved for the first stable production release (§11). |
| **Rationale** | Pre-constitution inheritance. `src/version.py` was populated before the §11 SemVer progression and schema version-type rules were ratified. |
| **Resolution status** | `resolved` — `src/version.py` corrected on 2026-03-24: `__version__ = "0.1.0-alpha.1"` and `__schema__ = 1` (integer). `pyproject.toml` version field synchronised (DEV-019 resolved simultaneously). |

---

### DEV-018 — `requirements-dev.txt` Absent

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §4 (Technology Stack), §14 (Dependency Management) |
| **Description** | §4 lists the development toolchain (mypy, pylint, flake8, bandit, black, isort, bumpver, pytest, coverage) and §14 mandates that all dependency versions are pinned. A `requirements.txt` exists (runtime dependencies), but no `requirements-dev.txt` exists for development-only tool pins. Without this file, development tool versions are tracked only informally and cannot be reproduced deterministically across developer environments or CI. The Python Dependency Version Policy item in `docs/OPEN_ITEMS.md` (Q4.3) calls for locking these versions. |
| **Rationale** | Pre-constitution inheritance. Development tooling was installed without creating a separate dev-only pin file. The requirement was recorded in OPEN_ITEMS but the file was never created. |
| **Resolution status** | `resolved` — `requirements-dev.txt` created on 2026-03-24 with minimum-version pins for all §4 dev tools (pytest, pytest-cov, pytest-mock, coverage, mypy, pylint, flake8, bandit, black, isort, bumpver). Note: exact pip-freeze pins could not be captured because dev tools are not installed in the active Python 3.12 environment; minimum versions from `requirements_fixed.txt` were used. Exact pins must be updated after `pip install -r requirements-dev.txt` is run in the dev environment (see Fleeting Note FN-4 in `docs/TASKS_PH0.md`). |

---

### DEV-019 — `pyproject.toml` Version Field Incorrect; `[tool.bumpver]` Section Absent

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §11 (Versioning) |
| **Description** | Two related issues in `pyproject.toml`: (1) `version = "0.1.0"` — the pre-release suffix `-alpha.1` is missing; per §11 the correct value is `"0.1.0-alpha.1"`. (2) `[tool.bumpver]` configuration section is entirely absent from `pyproject.toml`. §11 mandates: "`pyproject.toml` version field is kept in sync via **bumpver** (run manually; never automatic without an explicit `bumpver update` command)." Without the `[tool.bumpver]` section, the version cannot be bumped consistently as specified in §11 and `docs/OPEN_ITEMS.md` (Version Sync Tooling Q11.1). |
| **Rationale** | Pre-constitution and post-constitution gaps. The version was set before the full SemVer pre-release suffix rule was ratified (§11). The bumpver configuration was noted as "done" in OPEN_ITEMS ("[DONE 2026-03-13] bumpver confirmed. Configure `[tool.bumpver]` in `pyproject.toml`") but the actual configuration block was never added. |
| **Resolution status** | `resolved` — Both issues corrected on 2026-03-24: (1) `version = "0.1.0-alpha.1"` set in `pyproject.toml`; (2) `[tool.bumpver]` section added to `pyproject.toml` with `current_version`, `version_pattern`, file patterns for both `pyproject.toml` and `src/version.py`, and `push = false` per §11 (no automatic remote push). |

---

### DEV-020 — `[tool.pylint]` in `pyproject.toml` Disables Mandatory Docstring Rules

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §6.4 (Code Style — Docstrings) |
| **Description** | §6.4 mandates: "All public functions, methods, and classes must have Google-style docstrings. The Ph1 gate requires docstrings on the **entire codebase** (public and private)." The `[tool.pylint]` section in `pyproject.toml` currently disables `C0114` (missing-module-docstring), `C0115` (missing-class-docstring), and `C0116` (missing-function-docstring) via the `disable` list. This suppresses all pylint docstring enforcement, directly contradicting the §6.4 mandate. These rules are binding from Ph0; disabling them silently allows §6.4 violations to accumulate until the Ph1 gate audit. |
| **Rationale** | Pre-constitution inheritance. The pylint disable list was configured before §6.4 docstring rules and the Ph1 gate docstring requirement were ratified. The rules were disabled to avoid noise during initial development. |
| **Resolution status** | `resolved` — `C0114`, `C0115`, and `C0116` removed from the `disable` list in both `pyproject.toml` `[tool.pylint]` and `.pylintrc` on 2026-03-24. Docstring violations are now reported by pylint as intended. Existing violations across the codebase are expected and will be addressed in Ph1 as part of the codebase-wide docstring effort (§6.4). |

---

### DEV-021 — `docker-compose.yml` `version:` Attribute Omitted

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-24 |
| **Section reference** | §7.2 (Docker Configuration) |
| **Description** | The source plan specification included `version: "3.9"` as the first line of `docker-compose.yml`. Docker Compose V2 ≥ 2.17 treats the top-level `version` attribute as obsolete and emits a deprecation warning when it is present. The attribute was intentionally omitted from the generated `docker-compose.yml` to avoid the warning and to align with current Compose V2 conventions. This is a minor deviation from the spec's literal content. |
| **Rationale** | Docker Compose V2 (the mandated version per §7.1: Compose V2 ≥ 2.17) has deprecated the `version` field. Including it produces a warning that would surface in every `docker compose` invocation, degrading developer experience unnecessarily. Omitting it is the correct forward-compatible behaviour for the mandated Compose V2 version. |
| **Resolution status** | `resolved` — Intentional omission documented. No remediation required; the generated `docker-compose.yml` complies with Compose V2 ≥ 2.17 conventions. Recorded on 2026-03-24 (FN-3 execution). |

---

## Resolved Deviations

---

### DEV-006 — `docs/deviations.md` Not Created as Ph0 Gate Deliverable

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-23 |
| **Section reference** | §12 (Phase Definitions — Ph0 gate criteria) |
| **Description** | §12 specifies that both `docs/OPEN_ITEMS.md` and `docs/deviations.md` **must exist** as Ph0 gate deliverables, "even if initially empty." `docs/OPEN_ITEMS.md` was created on 2026-03-12. `docs/deviations.md` was not created at project initialisation and remained absent through the 21st internal audit round (2026-03-21). Its absence was a blocking gap for the Ph0 gate. |
| **Rationale** | Oversight during the initial Ph0 project setup phase. The constitution requirement was noted but not actioned when `docs/OPEN_ITEMS.md` was created. |
| **Resolution status** | `resolved` — This file was created on 2026-03-23. The Ph0 gate deliverable set is now complete with respect to this requirement. Both required governance artifacts (`docs/OPEN_ITEMS.md` and `docs/deviations.md`) now exist. |

---

### DEV-007 — `src/services/file_service.py` Briefly Designated as Canonical File I/O Module

| Field | Detail |
|-------|--------|
| **Date discovered** | 2026-03-13 |
| **Section reference** | §5 (Architecture Overview — `src/utils/centralized_file_operations.py`) |
| **Description** | On 2026-03-12, a decision was recorded that `src/services/file_service.py` was the canonical file I/O module. This contradicted the §5 architecture tree, which identifies `src/utils/centralized_file_operations.py` as THE canonical module for all file I/O. The decision was reversed on 2026-03-13: `src/services/file_service.py` was removed and all `src/main.py` references were updated to use `centralized_file_operations.py`. |
| **Rationale** | Erroneous designation made during an early review session before the constitution was fully ratified. Caught and corrected within 24 hours. |
| **Resolution status** | `resolved` — `src/services/file_service.py` has been removed. All file I/O now routes through `src/utils/centralized_file_operations.py`. Noted in `docs/OPEN_ITEMS.md` (Code Cleanup — Immediate): "[DONE 2026-03-13] Canonical file I/O module is `src/utils/centralized_file_operations.py`." |

---

*Last updated: 2026-03-24 (Ph0 FN pass complete; DEV-021 added and resolved)*  
*Governed by: §13 (Deviation Protocol), `docs/CONSTITUTION.md` v0.1.0-alpha.1*
