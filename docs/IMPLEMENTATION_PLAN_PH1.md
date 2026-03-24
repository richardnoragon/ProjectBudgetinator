# ProjectBudgetinator — Phase 1 Implementation Plan

**Target version**: `v0.1.0-alpha.2`  
**Target branch**: `develop` (feature branches merged per §6.1 and §6.8)  
**Gate tag**: `v0.1.0-alpha.2` (applied to `master` after all milestones pass)  
**Reference documents**:
- `docs/CONSTITUTION.md` — authoritative specification (§ references throughout)
- `docs/deviations.md` — active deviation log (DEV-NNN references throughout)
- `docs/OPEN_ITEMS.md` — deferred decisions and pending deliverables (section names cited)

**Plan status**: ACTIVE — Ph1 in progress (activated 2026-03-24 after `v0.1.0-alpha.1` gate on `master`)

---

## 1. Ph1 Gate Criteria (§12)

The following conditions must **all** pass before the gate tag `v0.1.0-alpha.2` is applied.
They are reproduced here verbatim from §12 as the acceptance criteria for M13.

| # | Gate criterion | Source |
|---|---|---|
| G-1 | All Ph1 objectives complete (see §2 Milestone Summary) | §12 |
| G-2 | `python run_static_analysis.py --phase-gate` exits clean: zero errors (mypy strict, flake8, bandit HIGH); pylint ≥ 9.0/10; Bandit MEDIUM resolved | §6.3, §12 |
| G-3 | `docker compose up` runs the application without error | §7.1, §12 |
| G-4 | 80% branch coverage across the **entire codebase** | §6.2, §12 |
| G-5 | Google-style docstrings on all public **and** private callables/classes (including `__init__`, `@property`, `@staticmethod`, `@classmethod`) in `src/` and `scripts/`; module-level constants excluded; **test modules exempt at Ph1** (deferred to Ph2 gate per §12) | §6.4, §12 |
| G-6 | `docs/error_codes.md` exists; every `ERR-NNNN` code assigned anywhere in code is registered with all 5 required fields (`code`, `description`, `trigger_condition`, `user_facing_message`, `severity`) | §6.5, §12 |
| G-7 | Startup checklist steps 1–4 and 6–8 active and passing; step 5 present in the checklist UI but displayed as **⚠️ INTENTIONALLY SKIPPED**; `ENABLE_STALE_LOCK_CHECK` environment variable exists in `docker-compose.yml` (set to `false` / empty) | §9, §12 |
| G-8 | A test imports every module under `src/` inside the production Docker image (i.e., with `devtools.py` absent) and confirms no `ImportError` is raised — verifying zero direct `devtools` imports survive in production code | §P-10, §12 |

No inline suppression (`# noqa`, `# type: ignore`, `# pylint: disable`) may appear without an accompanying inline comment explaining why. This rule is binding from Ph0. (§6.3)

---

## 2. Milestone Summary and Critical Path

| ID | Milestone | Blocks | Key CONSTITUTION refs | DEV refs | OPEN_ITEMS section |
|----|---|---|---|---|---|
| **M1** | Python 3.12 migration + dependency audit | M12 | §4, §7.1 | — | Python EOL Migration; Python Dependency Version Policy |
| **M2** | Architecture scaffold — create all §5 canonical stubs | M3–M11 | §5 | DEV-005, DEV-008–DEV-014 | Architecture Gaps — Identified 2026-03-23 |
| **M3** | Exception hierarchy (`src/exceptions/`) | M4, M5, M8 | §5, §6.5 | DEV-005 | Architecture Gaps — `src/exceptions/exceptions.py` |
| **M4** | Config modules (`src/config/`) | M5, M9 | §5, §7.1 | DEV-008 | Architecture Gaps — `src/config/` Canonical Modules |
| **M5** | Core modules skeleton (`src/core/`) | M8, M9 | §5, §5.1, §6.5, §8.4 | DEV-009 | Architecture Gaps — `src/core/` Canonical Modules |
| **M6** | Auth module cleanup + Ph1 stub | M9 | §5, §10 | DEV-010 | Architecture Gaps — `src/auth/` Extra Modules |
| **M7** | Services + db/ + validation/ scaffold | M8, M9 | §5 | DEV-011, DEV-012, DEV-013, DEV-014 | Architecture Gaps — `src/services/`; `src/db/`; `src/validation/` |
| **M8** | Tkinter → PyQt6 full migration | M9, M10 | §4, §9 | DEV-001, DEV-002, DEV-003, DEV-013 | Code Cleanup — Immediate / Pre-Beta Blockers |
| **M9** | Startup sequence implementation (§8.4 heal + §9 checklist) | M10 | §8.4, §9 | DEV-004 | File Lock Stale Behaviour |
| **M10** | PyQt6 template editor + file open (§2.2a/§2.2b) | M11, M13 | §2.1, §2.2a, §2.2b, §5.1, §9 | DEV-013, DEV-015 | Ph1 Deliverables — Greeting Screen Welcome / Welcome Back |
| **M11** | Ph1 documentation deliverables | M13 | §2.1, §2.3, §6.5, §7.3, §14.2 | DEV-015 | Ph1 Deliverables — Pending Creation |
| **M12** | Docker hardening + build reproducibility | M13 | §7.1, §7.2, §7.3 | — | Docker Environment — Deferred; Dockerfile Build Checksum; Template Packaging |
| **M13** | Gate verification — tests, docstrings, static analysis, tag | — | §6.2, §6.3, §6.4, §12 | all open | all |

**Critical path**: M1 → M2 → {M3, M4} → M5 → {M6, M7} → M8 → M9 → M10 → {M11, M12} → M13

M3 and M4 may execute in parallel after M2. M6 and M7 may execute in parallel after M5. M11 and M12 may execute in parallel after M10.

---

## 3. Branch Strategy (§6.1, §6.8)

Each milestone is implemented on a dedicated feature branch following the pattern `feature/<name>`. All feature branches merge into `develop`; no direct commits to `develop` or `master`. Every merge into `develop` requires a self-review using the §6.7 checklist noted in the merge commit body (e.g., `Reviewed: §6.7 checklist passed.`).

**Merge from `develop` to `master`** at the Ph1 gate requires all three conditions per §6.1:
- (a) `python run_static_analysis.py --phase-gate` clean (G-2)
- (b) Branch coverage ≥ 80% (G-4)
- (c) Merge commit tagged `v0.1.0-alpha.2`

Suggested branch names per milestone:

| Branch | Milestone |
|---|---|
| `feature/python312-migration` | M1 |
| `feature/arch-scaffold` | M2 |
| `feature/exception-hierarchy` | M3 |
| `feature/config-modules` | M4 |
| `feature/core-modules` | M5 |
| `feature/auth-stub` | M6 |
| `feature/services-db-validation` | M7 |
| `feature/pyqt6-migration` | M8 |
| `feature/startup-sequence` | M9 |
| `feature/template-editor-fileopen` | M10 |
| `feature/ph1-docs` | M11 |
| `feature/docker-hardening` | M12 |
| `feature/ph1-gate` | M13 |

Commit messages must follow Conventional Commits 1.0.0 (§6.8). Permitted types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `build`.

---

## 4. Technology Stack (Ph1 Reference)

Authoritative source: `docs/CONSTITUTION.md §4`. On any conflict, the Constitution governs.
This section consolidates the stack into one place for quick developer reference during Ph1.

### 4.1 Runtime Stack

| Layer | Technology | Ph1-specific notes |
|---|---|---|
| **Language** | **Python 3.12** | EOL migration is M1 (first milestone). `requires-python = ">=3.12"` in `pyproject.toml`; `python_version = 3.12` in `mypy.ini`. Docker base image: `python:3.12-slim@sha256:<digest>` — digest obtained at build time and committed (M1/M12, §7.2). |
| **GUI Framework** | **PyQt6** (pinned) | Sole permitted GUI framework (§4). Full Tkinter → PyQt6 migration is M8. GPL v3 — annotate in `requirements.txt` with `# GPLv3 — internal use only` (§14.4). Private/internal use only (§4 distribution note). |
| **xlsx Read/Write** | **openpyxl** (pinned) | Sole permitted xlsx library for all file-open loading and formula evaluation. Formulas evaluated in-app: `SUM`, `AVERAGE`, `IF`, and pure arithmetic. Written as Excel formula strings on save: `VLOOKUP`, `COUNTIF`, and others (§P-3). No COM/Excel dependency. |
| **Data Model** | **pandas** (pinned) | **Ph1 scope restriction (§4)**: `pandas` may only be used for: (a) mismatch report generation (§2.2b) and (b) comparison log preparation (§9.3 Compare). No other Ph1 code path may import or use `pandas`. All file-open loading uses `openpyxl` directly. |
| **Password Hashing** | **argon2-cffi** (pinned) | Argon2id is the sole approved algorithm for password storage (§10). `hashlib` and any other hashing library are prohibited for credentials. |
| **Logging** | Python `logging` (structured JSON) | JSON from day one (§6.5). Configured in `src/utils/logging_config.py`. JSONL format (one JSON object per line); `.log` extension. Pre-auth events: `logs/system/YYYY-MM-DD-system.log`. Post-auth: `logs/YYYY-MM-DD-<username>.log`. |

### 4.2 Development & QA Tools

Installed from `requirements-dev.txt`. **Never installed inside the Docker container.**

| Tool | Ph1 gate constraint | Config file |
|---|---|---|
| **mypy** | Zero errors. `strict = True` enforced. | `mypy.ini` |
| **pylint** | Score **≥ 9.0/10** at `--phase-gate` mode (G-2). All `C0114`/`C0115`/`C0116` (missing-docstring) rules enabled. | `.pylintrc` |
| **flake8** | Zero errors at G-2. | `.flake8` |
| **bandit** | Zero HIGH findings; **zero MEDIUM** findings at `--phase-gate` mode (G-2). | `.bandit` |
| **black** | Auto-format before any gate check. | `pyproject.toml [tool.black]`, `target-version = ["py312"]` |
| **isort** | Import ordering before any gate check. | `pyproject.toml [tool.isort]` |
| **pytest + pytest-cov** | **80% branch coverage** across entire `src/` (G-4). `pytest --cov=src --cov-branch`. `mask_engine.py` must individually reach 80% branch coverage (§12 explicit requirement). | `pytest.ini` |
| **bumpver** | Version management. Ph1 gate bump: `0.1.0-alpha.1` → `0.1.0-alpha.2` (M13). Updates `src/version.py`, `pyproject.toml`, log headers. | `pyproject.toml [tool.bumpver]` |

All inline suppressions (`# noqa`, `# type: ignore`, `# pylint: disable`) **must** include an inline explanatory comment (§6.3 — binding from Ph0).

### 4.3 Container Stack

| Component | Version / constraint | Ph1 notes |
|---|---|---|
| **Docker Engine** | ≥ 23.0 | Minimum per §4. |
| **Docker Compose V2** | ≥ 2.17 | No `version:` top-level attribute in `docker-compose.yml` (Compose V2 ≥ 2.17 alignment; DEV-021 resolved). |
| **Base image** | `python:3.12-slim@sha256:<digest>` | Digest committed in M1; finalised in M12 (§7.2 SHA-256 pinning). |
| **Display** | VNC (default) | Stack decision — TigerVNC / x11vnc / Xvfb+x11vnc — is M12.3 deliverable (OPEN_ITEMS FN-1(Ph1)). Ph1 `Dockerfile` has a clearly labelled **commented block** at the VNC integration point (§7.1 Ph1 requirement); no packages installed until M12 decides. noVNC (browser-based) available as alternative (§7.1). |

**Required `docker-compose.yml` environment variables at Ph1**:

| Variable | Value | Purpose |
|---|---|---|
| `ENABLE_STALE_LOCK_CHECK` | `false` / empty | G-7 gate criterion. Step 5 of the startup checklist displays **⚠️ INTENTIONALLY SKIPPED** when this is falsy. |
| `PB_DEV_MODE` | unset in `docker-compose.yml` | Set to `1` in `docker-compose.dev.yml` only. Bypasses template SHA-256 check at startup step 2 (§7.3). Never committed to the production compose file. |

**Required `.dockerignore` exclusions** (§P-10, §7.2):
`src/devtools.py`, `docs/`, `tests/`, `dist/`, `build/`, `.spec`, `*.pyc`, `__pycache__/`, `.git/`, `runtime/`

### 4.4 Build & Packaging Toolchain

These tools are pinned in `requirements-build.txt` (**Ph1 deliverable — M11.5**).
They are **not** installed inside the Docker container (two-layer enforcement: absent from `requirements.txt`; `.dockerignore` excludes `dist/`, `build/`, `.spec`).

| Tool | Pinned version |
|---|---|
| **PyInstaller** | `6.14.1` |
| **Briefcase** | `0.3.23` |

`requirements-build.txt` must exist before the Ph1 gate (G-1). Any GPL v3 packages must be annotated `# GPLv3 — internal use only` (§14.4). The license-audit script is a **Ph2 deliverable** — not required before Ph1 gate (§14.4).

### 4.5 Ph1 Code-Writing Constraints

These constraints are enforced codebase-wide from the first Ph1 commit. Violations are gate blockers.

| Constraint | Applies to | Source |
|---|---|---|
| No `pandas` except mismatch reports + comparison logs | All Ph1 code | §4 Ph1 restriction |
| `openpyxl` only for file-open loading — no `pandas` reads | `workbook.py`, `main_window.py`, all open paths | §4 |
| `except BaseException:` only in `App.notify()` + top-level hook | `src/core/error.py`, `src/main.py` | §6.5 |
| All file I/O routed through `centralized_file_operations.py` | `src/config/`, `src/services/`, any `open()` call | §5 utils contract |
| `accounts.json` read/write exclusively via `ConfigReader`/`ConfigWriter` | All call sites | §7.1 |
| Argon2id only for password hashing — not `hashlib` | `src/auth/` | §10 |
| No hardcoded UI text — all strings from `src/utils/strings.py` | All `src/gui/` modules | §5, §9 |
| Conditional devtools import pattern only — no direct `import devtools` | All production modules | §P-10 (G-8 gate criterion) |
| No `# noqa` / `# type: ignore` / `# pylint: disable` without inline comment | Entire `src/` tree | §6.3 (binding from Ph0) |
| `export_service.py` and `reporting_service.py` must be **absent** — no stubs | `src/services/` | §5 architecture tree note |
| Test modules exempt from G-5 docstring requirement at Ph1 | `tests/` | §12 (deferred to Ph2 gate) |
| `src/db/` stubs raise `NotImplementedError` — MySQL is Ph2+ only | `src/db/` | §4, §5 |
| `Workbook` is the sole caller of `mask_engine.validate_consistency()` | All modules | §5.1 coordinator contract |

---

## M1 — Python 3.12 Migration + Dependency Audit

**Feature branch**: `feature/python312-migration`  
**CONSTITUTION**: §4 (Technology Stack), §7.1 (Container Requirements)  
**OPEN_ITEMS sections**: "Python EOL Migration (Q4.1 / Q7.1) — HIGH PRIORITY"; "Python Dependency Version Policy (Q4.3 / Q4.1) — HIGH PRIORITY"; "Technology Stack Table — Latest vs Pinned (Q4.1)"

### Rationale
Python 3.8 reached EOL in October 2024. §4 designates the migration to Python 3.11 or 3.12 HIGH PRIORITY. §7.1 specifies that the Docker base image (`python:3.8-slim`) and `requirements.txt` must be updated together on `develop`; temporary divergence is only permitted within the migration feature branch. Per §4: "immediately after the constitution is approved, all `requirements*.txt` files are reviewed to confirm they are current; a compatibility review then determines the acceptable Python and package target versions before any migration commit is made."

### Deliverables

1. **Compatibility review** (documentation commit first)
   - Audit `requirements.txt`, `requirements-dev.txt` for Python 3.12 compatibility.
   - Confirm all pinned packages — pandas, openpyxl, PyQt6, pytest, mypy, pylint, flake8, bandit, black, isort, bumpver, argon2-cffi — have wheels for Python 3.12.
   - Document findings in a commit to `docs/` (e.g., `docs/python312_compat_review.md`) before any code change is made. **This document is the "compatibility review" mandated by §4; it is the first commit of this branch.**
   - Update `docs/OPEN_ITEMS.md` "Python EOL Migration" item from `[ ]` to `[x]` in the same commit.

2. **`requirements.txt`** — re-pin all runtime dependencies using `pip freeze` output under Python 3.12 (§14.2). Exact versions required.

3. **`requirements-dev.txt`** — re-pin all dev tools under Python 3.12.

4. **`pyproject.toml`** — update `requires-python` to `>=3.12`.

5. **`mypy.ini`** — update `python_version = 3.12`.

6. **`Dockerfile`** — update base image from `python:3.8-slim` to `python:3.12-slim@sha256:<digest>`. The SHA-256 digest pins must be obtained from Docker Hub at migration time and committed. (The SHA-256 pinning rule is a §7.2 requirement; the base image update and digest pin may be executed together in M12 if preferred, but the tag change itself belongs in M1.)

7. **Full static analysis pass** — run `python run_static_analysis.py` after migration; resolve any new findings introduced by the Python version change before merging to `develop`.

### Tech notes
- Python 3.12 removes `distutils` and changes several stdlib modules. Verify no project code or dependencies rely on these.
- Use `pyenv` or Docker multi-stage to test the migration locally before committing.
- The `docker-compose.yml` `user: "1000:1000"` default (§7.1) is unaffected by this change.

---

## M2 — Architecture Scaffold (Create All §5 Canonical Stubs)

**Feature branch**: `feature/arch-scaffold`  
**CONSTITUTION**: §5 (Architecture Overview)  
**DEV refs**: DEV-005, DEV-008, DEV-009, DEV-010, DEV-011, DEV-012, DEV-013, DEV-014  
**OPEN_ITEMS sections**: "Architecture Gaps — Identified 2026-03-23" (all subsections)

### Rationale
The §5 architecture tree is the authoritative canonical layout. Ten deviations (DEV-005, DEV-008–DEV-014) document structural mismatches. M2 creates the skeleton of every §5-mandated module/directory as empty or minimal stubs so that downstream milestones (M3–M11) can fill in implementations without further structural work.

### Deliverables

The following directories and stub files must exist after M2. **Creation order matters for import resolution**; create in the order listed.

#### 1. `src/exceptions/`
- `src/exceptions/__init__.py` — update to contain only a forward declaration importing from `exceptions.py` (the actual import is completed in M3). For M2, the file may be empty or contain a comment `# Re-exports populated in M3`.
- `src/exceptions/exceptions.py` — empty file with module docstring only. **Do not implement yet (M3)**.

#### 2. `src/config/`
- `src/config/config_reader.py` — stub with module docstring; class `ConfigReader` stubbed with all public methods raising `ConfigError` or returning `None` (implementation in M4).
- `src/config/config_writer.py` — stub; class `ConfigWriter` stubbed similarly.
- `src/config/defaults.py` — stub; empty `DEFAULTS: dict` constant.
- The 6 non-canonical modules (`config_integration.py`, `dynamic_config.py`, `workpackage_table_format.py`, `partner_table_format.py`, `fix_format.py`, `excel_mappings.py`) are not deleted in M2; deletion is handled in M4 after call-site migration.

#### 3. `src/core/`
- `src/core/template.py` — stub; class `Template` stubbed.
- `src/core/workbook.py` — stub; class `Workbook` stubbed.
- `src/core/mask_engine.py` — stub; class `MaskEngine` stubbed (functional passthrough in M5).
- `src/core/error.py` — stub; class `App(QApplication)` stubbed.
- `src/core/heal.py` — stub; `HealEvent` dataclass stubbed (full implementation in M5).

#### 4. `src/auth/__init__.py`
- Ensure it exposes `perform_mfa_if_enabled()` as a stub (returns `True` always at this stage; full Ph1 behaviour implemented in M6).

#### 5. `src/services/`
- `src/services/backup_service.py` — stub; class `BackupService` stubbed.
- The 4 non-canonical modules are not yet deleted (M7 handles migration).

#### 6. `src/db/` — **new directory** (rename of `src/database/`)
- `src/db/__init__.py` — empty.
- `src/db/connection.py` — stub; every public method raises `NotImplementedError` directly.
- `src/db/schema.py` — stub; same.
- `src/db/audit_repository.py` — stub; same.
- `src/database/` contents (`db_manager.py`, `models.py`) are migrated/removed in M7.

#### 7. `src/validation/` — **new package** (restructure of `src/validation.py`)
- `src/validation/__init__.py` — empty or re-exports.
- `src/validation/schema_validator.py` — stub; class `SchemaValidator` stubbed.
- `src/validation/input_validator.py` — stub; class `InputValidator` stubbed.
- `src/validation/rules.py` — stub; class `BaseRule` stubbed; `SUM_TOLERANCE: float = 0.01` constant defined (§8.2). **`BaseRule` must be importable at M2**: `from src.validation.rules import BaseRule`.
- `src/validation.py` is not deleted yet (M7 handles migration of call sites).

#### 8. `src/gui/` — canonical PyQt6 module stubs
- `src/gui/main_window.py` — stub; class `MainWindow(QMainWindow)` stubbed; conditional `devtools` import pattern (§9.1) present as the approved template:
  ```python
  try:
      import src.devtools as _devtools
      _DEVTOOLS_AVAILABLE = True
  except ImportError:
      _DEVTOOLS_AVAILABLE = False
  ```
- `src/gui/template_editor.py` — stub; class `TemplateEditor(QWidget)` stubbed.
- `src/gui/table_view.py` — stub; class `TableView(QTableWidget)` stubbed.

#### 9. `src/utils/` — verify canonical set
- Confirm `centralized_file_operations.py`, `logging_config.py`, `strings.py` all exist. Create any that are missing as empty stubs.

#### 10. `runtime/instances/` directory
- Create empty directory with `.gitkeep` (required by §8.4 startup heal rule for instance registration files).

### Tech notes
- M2 is a purely structural commit. No business logic is implemented.
- All stubs must have Google-style module docstrings (to avoid retroactively adding them for G-5 at M13).
- Every stub `class`/function must have at least a one-line Google-style docstring.
- No `# noqa` or `# type: ignore` suppression allowed without an inline comment (§6.3).
- Commit type: `refactor(arch): create §5 canonical directory and stub structure`.

---

## M3 — Exception Hierarchy

**Feature branch**: `feature/exception-hierarchy`  
**CONSTITUTION**: §5, §6.5 (Error Handling)  
**DEV refs**: DEV-005  
**OPEN_ITEMS sections**: "Architecture Gaps — `src/exceptions/exceptions.py` and §6.5 Hierarchy (§5, §6.5) — Ph1 Gate Blocker"

### Rationale
§6.5 mandates exactly 9 exception classes before the Ph1 gate. None currently exist under their canonical names. The non-canonical modules (`budget_exceptions.py`, `database_exceptions.py`) must be phased out; all application code uses the short-form import `from src.exceptions import WorkbookError` exclusively.

### Deliverables

#### `src/exceptions/exceptions.py` — full implementation
Implement all 9 classes in **one module**. Deep-path import (`from src.exceptions.exceptions import ...`) is non-canonical (§5); all callers use only the package short form.

```
ProjectBudgetinatorError        # Base — all application exceptions; accepts message + optional error_code (ERR-NNNN)
├── TemplateError               # Template missing, corrupted, schema mismatch
├── WorkbookError               # Workbook open/save/close failures
│   └── LockError               # File lock acquisition or release failure
├── MaskEngineError             # Circular dependency, cascade limit, eval failure
├── ValidationError             # Input validation failure (hard block + plausibility)
├── ConfigError                 # Config file missing, corrupted, or unreadable
├── SecurityError               # Auth/authorisation failure, credential error
├── IntegrityError              # Checksum mismatch, data consistency violation
└── BackupError                 # Backup write failure
```

Each class must:
- Inherit correctly to establish the hierarchy above.
- Accept `message: str` and `error_code: str | None = None` in `__init__`.
- Have a complete Google-style docstring with at minimum one usage example (§6.4 — complex API rule).
- Carry a class-level `default_error_code: str` attribute (e.g., `ERR-0001`) that is registered in `docs/error_codes.md` (M11 populates the registry; M3 assigns the codes).

#### `src/exceptions/__init__.py` — re-export all 9 classes
```python
from src.exceptions.exceptions import (
    ProjectBudgetinatorError,
    TemplateError,
    WorkbookError,
    LockError,
    MaskEngineError,
    ValidationError,
    ConfigError,
    SecurityError,
    IntegrityError,
    BackupError,
)
__all__ = [...]
```
The deep-path module `src.exceptions.exceptions` is imported here but **must not be imported directly** anywhere else in the codebase.

#### Migration of call sites
- Identify all imports of `budget_exceptions.py` and `database_exceptions.py`.
- Map existing exception types to the canonical hierarchy (e.g., `DatabaseError` → `WorkbookError` or a custom subclass; `BudgetValidationError` → `ValidationError`).
- Update all call sites.
- Delete `budget_exceptions.py` and `database_exceptions.py` after all call sites are migrated.

### Tech notes
- Error codes assigned in M3 must be added to `docs/error_codes.md` in M11. Keep a running list during M3 implementation.
- The `LockError` class is a child of `WorkbookError` per §6.5.
- `ConfigError` is caught in the startup heal sequence (§8.4) — the heal code uses this exception type; make sure the interface is forward-compatible.

---

## M4 — Config Modules (`src/config/`)

**Feature branch**: `feature/config-modules`  
**CONSTITUTION**: §5, §7.1 (Container Requirements — accounts.json access rule)  
**DEV refs**: DEV-008  
**OPEN_ITEMS sections**: "Architecture Gaps — `src/config/` Canonical Modules (§5) — Ph1 Deliverables"

### Rationale
§7.1 states `accounts.json` must be read and written **exclusively** through `src/config/config_reader.py` and `src/config/config_writer.py`. Three modules are mandated Ph1 deliverables; six non-canonical modules need disposition.

### Deliverables

#### `src/config/defaults.py`
- A single module containing `DEFAULTS: dict[str, Any]` — the authoritative default values for every config key defined in §9.2 (user preferences table).
- Required keys (from §9.2): `"theme"`, `"startup_verbose"`, `"show_welcome_back"`, `"active_config"`, `"default_open_path"`, `"default_save_path"`, `"change_highlight"` (nested: `"enabled"`, `"depth"`), `"undo_depth"`, `"cascade_depth_limit"`, `"lock_timeout"`, `"journal_session_count"`, `"language"`, `"mismatch_export_mode"`, `"onboarding_complete"`.
- All default values must exactly match the §9.2 table defaults.
- Module docstring required; no class needed (module-level constants are exempt from docstring per §6.4, but the module itself needs a docstring).

#### `src/config/config_reader.py`
Class `ConfigReader`:
- `read_config(path: Path) -> dict[str, Any]` — reads and parses a JSON config file. Uses `centralized_file_operations.py` for all file I/O (§5 utils rule). Raises `ConfigError` on missing file or parse error (§6.5).
- `read_accounts(path: Path) -> list[dict[str, Any]]` — reads `accounts.json`. This is the **only permitted entry point** for reading account data (§7.1 access rule).
- `get_user_config(username: str, config_dir: Path) -> dict[str, Any]` — reads `user_<username>.config.json`, merging missing keys from `DEFAULTS` (§8.4 partial-repair behaviour).
- Must raise `SecurityError` (not `ConfigError`) if `accounts.json` is missing (§8.4: hard security error).

#### `src/config/config_writer.py`
Class `ConfigWriter`:
- `write_config(data: dict[str, Any], path: Path) -> None` — writes config **atomically**: write to `<path>.tmp`, then rename — never writes directly to the target file (prevents partial-write corruption). Uses `centralized_file_operations.py`.
- `write_accounts(data: list[dict[str, Any]], path: Path) -> None` — writes `accounts.json`. The **only permitted entry point** for writing account data (§7.1). Must validate that no `password_hash` value is stored as plaintext (basic security boundary check).
- Any caller in `src/auth/` or elsewhere that attempts direct file I/O on config files must be replaced with these methods.

#### Disposition of 6 non-canonical modules
For each of `config_integration.py`, `dynamic_config.py`, `workpackage_table_format.py`, `partner_table_format.py`, `fix_format.py`, `excel_mappings.py`:
- If the module's functionality maps to a canonical module: migrate the logic and delete the source file.
- If no canonical mapping exists and the functionality is needed: raise a constitution amendment request (documented as a deviation entry in `docs/deviations.md`) before retaining the file.
- If the functionality is superseded: delete the file and update all call sites.

### Tech notes
- Atomic write pattern: `Path.write_text()` on a temp path + `os.replace()` (POSIX-safe rename). Windows `os.replace()` is atomic since Python 3.3.
- All file I/O in `config_reader.py` and `config_writer.py` must route through `centralized_file_operations.py` — these two config modules must not call `open()` or `Path.read_text()` directly.
- `config/deprecation_policy.json` is an existing Ph1 deliverable (confirmed present at Ph0); startup heal reads it in M9.

---

## M5 — Core Modules Skeleton (`src/core/`)

**Feature branch**: `feature/core-modules`  
**CONSTITUTION**: §5, §5.1 (Mask Engine), §6.5 (Error Handling), §8.4 (Startup Integrity & Heal)  
**DEV refs**: DEV-009  
**OPEN_ITEMS sections**: "Architecture Gaps — `src/core/` Canonical Modules (§5, §8.4) — Ph1 Deliverables"; "HealEvent Class and `src/core/heal.py` (§8.4) — Ph1 Deliverable"

### Rationale
Five canonical modules are mandated by §5 and §8.4. None exist. M5 creates their full Ph1 implementations (heal and error as complete; template, workbook, mask_engine as functional Ph1 skeletons). Five non-canonical modules must be migrated or removed.

### Deliverables

#### `src/core/heal.py` — complete Ph1 implementation (§8.4)
- `HealEvent` dataclass: fields `timestamp: str` (ISO 8601), `condition: str`, `action: str`, `level: str` (one of `INFO`, `WARNING`, `CRITICAL`), `detail: str | None = None`.
- `HealLog` class: wraps `list[HealEvent]`; exposes `add(event: HealEvent)`, `flush_to_logger(logger)`, `has_actions() -> bool`, `summary_text() -> str` (for the §8.4 modal dialog message).
- The startup heal controller (implemented fully in M9) uses `HealLog` to buffer pre-auth events (written to `YYYY-MM-DD-system.log`) and post-auth events (written to `YYYY-MM-DD-<username>.log` per §8.4).
- **`HealEvent` must exist before the Ph1 gate** (§8.4 mandate).

#### `src/core/error.py` — complete Ph1 implementation (§6.5)
- `class App(QApplication)` — overrides `notify(receiver, event)` to catch any unhandled Python exception raised inside the Qt event loop. On exception: log at CRITICAL via structured logger, show crash dialog, call `sys.exit(1)`. Must use `except BaseException:` (§6.5 — "must use `except BaseException:`").
- `sys.excepthook` replacement is installed in `main.py` (not here), but the crash dialog helper is defined here and imported in `main.py`.
- `crash_dialog(error_code: str, message: str) -> None` — creates a modal `QMessageBox` with plain-language message and `ERR-NNNN` reference code. Called by both the `App.notify` override and the `main.py` top-level hook.
- These two handlers are the **only permitted exceptions** to the log+re-raise §6.5 rule; all other handlers inside the application must log and re-raise (§6.5).

#### `src/core/template.py` — Ph1 skeleton  
Class `Template`:
- `load(path: Path) -> "Template"` — loads template `.xlsx` using openpyxl; reads `_TemplateMetadata` sheet cell A1 for stored SHA-256; raises `TemplateError` if sheet is absent (§7.3 hard block).
- `verify_integrity() -> bool` — recomputes SHA-256 over file content excluding `_TemplateMetadata` sheet; compares to stored value (§7.3). Returns `True` on match, raises `IntegrityError` on mismatch. **May be bypassed via `PB_DEV_MODE=1` environment variable for step 2 of startup checklist only** (§7.3).
- `load_rules(rules_path: Path) -> None` — imports `<template_name>_rules.py` companion module; stores as `self._rules`. Raises `TemplateError` if module is not importable.
- `sheet_names: list[str]` — property; returns expected sheet names for workbook validation.
- `column_headers(sheet: str) -> list[str]` — returns expected column headers for a given sheet.
- Template coherence check (`validate_rules_coherence()`) — verifies that every mask declared in `_rules.py` references dependency cells that appear in the corresponding Excel formula. Raises `TemplateError` on violation (§P-3 template coherence rule). This is called at startup checklist step 1.

#### `src/core/workbook.py` — Ph1 skeleton  
Class `Workbook` — **sole owner of in-memory workbook state** (§5):
- `open(path: Path, template: Template) -> None` — runs the authoritative file-open sequence (§9.3 Open flow): load → checksum eval → structural validation → ProjectBudgetinator auto-create → automatic backup → open for editing.
- `save(path: Path) -> None` — saves workbook; mask engine writes changed formulas on save.
- `validate_consistency() -> None` — **the only permitted call point for the mask engine's consistency check** (§5.1). Called after any programmatic data change. Raises `MaskEngineError` on violation.
- `startup_validate() -> None` — exposes mask engine's startup-validation entry point (circular dependency check, cascade depth check) routed via workbook.py as the single coordinator (§5.1). Called during startup checklist step 4 and step 8.
- `close() -> None` — releases `.lock` file, clears undo/redo stacks, clears partner registry cache (§2.2a).
- Never calls `mask_engine.validate_consistency()` directly from outside the `Workbook` class (§5.1 call contract).

#### `src/core/mask_engine.py` — Ph1 functional passthrough (§12)
**Ph1 stub behaviour per §12**: functional passthrough with correct public interface. Accepts rules, returns values unchanged. Does **not** raise `NotImplementedError`. Must achieve 80% branch coverage at the Ph1 gate.

- `class MaskEngine`:
  - `__init__(rules: Any) -> None` — stores rules; does not execute them.
  - `on_cell_commit(cell_ref: str, new_value: Any) -> list[tuple[str, Any]]` — Ph1: returns empty list (no cascade). Ph2 activates full enforcement.
  - `validate_consistency() -> None` — Ph1: no-op (passes always). Ph2 activates enforcement.
  - `check_circular_dependencies() -> None` — Ph1: no-op (no rules to check).
  - `check_cascade_depth(limit: int) -> None` — Ph1: no-op.
  - `write_formulas_on_save(workbook: Any) -> None` — Ph1: no-op.
  - All methods fully typed and documented (Google-style with usage examples for the complex ones per §6.4).

#### Disposition of 5 non-canonical modules
For each of `diagnostics.py`, `excel_service.py`, `initialize.py`, `preferences.py`, `project.py`:
- Audit call sites; migrate logic to the appropriate canonical module or delete.
- Any functionality that maps to a future phase's module (not Ph1) must either be removed or flagged with `not_implemented_yet()` from `devtools.py` (§P-10).
- `excel_service.py` logic that belongs to workbook open/save → migrate to `workbook.py`.
- `initialize.py` logic for startup → migrate to `heal.py` / startup sequence (M9).
- `preferences.py` / `project.py` → map to `config_reader.py`/`config_writer.py` (M4) or `workbook.py`.

### Tech notes
- The `Workbook` class is the single coordinator for all mask engine calls — no other module may call `mask_engine.validate_consistency()` (§5.1).
- `error.py` must use `except BaseException:` in both the `App.notify` override and in `main.py`'s top-level hook — using `except Exception:` is a §6.5 violation.
- Template SHA-256 checksum is computed **excluding the `_TemplateMetadata` sheet** (§7.3) to avoid circular dependency.

---

## M6 — Auth Module Cleanup + Ph1 Stub

**Feature branch**: `feature/auth-stub`  
**CONSTITUTION**: §5, §10 (Security)  
**DEV refs**: DEV-010  
**OPEN_ITEMS sections**: "Architecture Gaps — `src/auth/` Extra Modules (§5) — Requires Architecture Decision"; "Auth & User Identification (Q5.4) — UPDATED"

### Rationale
§5 specifies only `src/auth/__init__.py`. Five additional modules (`auth_manager.py`, `password_utils.py`, `profile_manager.py`, `session_manager.py`, `user_manager.py`) are present but non-canonical. An architecture decision must be made for each before the Ph1 gate (§12).

### Deliverables

#### Architecture decision (documented commit)
Before any code change, commit a decision document (or commit message) recording the disposition of each module:
- Option A: Consolidate needed logic into `__init__.py`.
- Option B: Retain under a formal constitution amendment (new deviation entry in `docs/deviations.md` with `elevated to new standard` status or `open` with rationale).
- Option C: Remove (if superseded by the canonical config/auth split in §7.1).

The most compliant path: retain `password_utils.py` (Argon2id hashing) and `user_manager.py` (account management) under a constitution amendment, since they serve distinct bounded purposes. All other modules (`auth_manager.py`, `profile_manager.py`, `session_manager.py`) should be consolidated into `__init__.py` or removed. This assessment is provided as implementation guidance; the project author decides.

#### `src/auth/__init__.py` — Ph1 complete implementation
Per §5 and §10:
- **Startup username prompt**: collect the login username from a `QInputDialog` or equivalent PyQt6 widget embedded within the startup checklist screen (§9, Step 6 — "embedded within the startup checklist screen — not a separate modal").
- **`perform_mfa_if_enabled(username: str, accounts: list[dict]) -> bool`**: Ph1 stub behaviour (§5):
  - Read the account entry for `username` from the passed `accounts` list.
  - If `mfa_secret` is `null` → return `True` immediately (no-op).
  - If `mfa_secret` is non-null → return `True` (no-op, stub).
  - Never raises `NotImplementedError` (§5 stub behaviour rule).
- **Login retry**: 5 total attempts (§10). Blank field submission does not consume an attempt (client-side validation). After 5 failures, 30-minute cooldown enforced; state persisted in `accounts.json` via `config_writer.py` (§10, §7.1 access rule).
- **Hard fail on null MFA + null email**: if `mfa_secret` and `registered_email` are both `null`, authentication is blocked with `SecurityError` (§10 exception account rule).
- **Account locked accounts check**: seeded accounts with both fields null are hard-blocked (§10).
- Uses `accounts.json` exclusively via `config_reader.py`/`config_writer.py` (§7.1 accounts.json access rule).

### Tech notes
- MFA `mfa_secret` encryption (AES-256-GCM via `/run/secrets/mfa_encryption_key`) is a Beta deliverable per §10; Ph1 stub leaves `mfa_secret` as `null` acceptable.
- Argon2id hashing for passwords is the sole approved algorithm (§10). The `password_utils.py` or equivalent must use `argon2-cffi` (not `hashlib`).
- Login retry counter `mfa_cooldown_failures` + `mfa_cooldown_expiry` are stored in `accounts.json` and read/written only via config modules (§10, §7.1).

---

## M7 — Services / DB / Validation Scaffold

**Feature branch**: `feature/services-db-validation`  
**CONSTITUTION**: §5  
**DEV refs**: DEV-011, DEV-012, DEV-013, DEV-014  
**OPEN_ITEMS sections**: "Architecture Gaps — `src/services/`"; "`src/db/` Placeholder Stubs (§5)"; "`src/validation/` Directory Structure (§5)"

### Rationale
Remaining non-canonical structural items that are not large enough to warrant their own milestones are resolved here.

### Deliverables

#### `src/services/backup_service.py` — Ph1 implementation
Class `BackupService` (§5, §8.5):
- `create_backup(source_path: Path, backups_dir: Path, username: str) -> Path` — creates a versioned backup named `<original_name>_backup_<YYYYMMDD_HHMMSS>.xlsx`. All file I/O through `centralized_file_operations.py`. Returns the backup path.
- If backup write fails: raises `BackupError`; the caller (workbook.py) aborts the file-open operation and notifies the user (§8.5).
- Filename collision (same-second reopen): silently overwrites the earlier backup (§8.5 accepted behaviour).

#### `src/services/` — non-canonical modules
- Audit `excel_service.py`, `partner_service.py`, `service_container.py`, `workpackage_service.py`.
- §5 explicitly prohibits `export_service.py` and `reporting_service.py` (must be absent, not even stubs — §5 note in architecture tree).
- Migrate any functionality needed for Ph1 into canonical modules or remove entirely.

#### `src/database/` → `src/db/` migration (complete)
- Rename `src/database/` to `src/db/`.
- Ensure the four stub files from M2 are in place: `__init__.py` (empty), `connection.py`, `schema.py`, `audit_repository.py` (all public methods raise `NotImplementedError` directly — not via `devtools.py`, §5).
- Migrate any needed logic from `db_manager.py` and `models.py`; delete both.
- Update all import paths across the codebase.

#### `src/validation/` — complete migration from flat file
- Ensure the three modules from M2 are populated (stubs → working implementations for Ph1):
  - `schema_validator.py` — `class SchemaValidator`: `validate(workbook_path: Path, template: Template) -> list[str]` returns list of mismatch descriptions (§2.2a/§2.2b).
  - `input_validator.py` — `class InputValidator`: `validate_cell(value: Any, cell_type: str, rules: list) -> tuple[bool, str | None]` returns `(valid, error_message)`.
  - `rules.py` — `class BaseRule`: abstract base; `SUM_TOLERANCE: float = 0.01` hardcoded constant (§8.2). `BaseRule` is importable as `from src.validation.rules import BaseRule`.
- All call sites importing `from src.validation import ...` (flat file) updated to `from src.validation.schema_validator import ...` etc.
- `src/validation.py` deleted after all call sites are migrated.

### Tech notes
- `SUM_TOLERANCE = 0.01` in `rules.py` is a **hardcoded constant** modifiable only in Dev Mode (§8.2). No config key, no template override.
- `backup_service.py` must route all file I/O through `centralized_file_operations.py` (§5 utils contract).

---

## M8 — Tkinter → PyQt6 Full Migration

**Feature branch**: `feature/pyqt6-migration`  
**CONSTITUTION**: §4 (Technology Stack), §9 (User Experience — startup screen), §5 (Architecture)  
**DEV refs**: DEV-001, DEV-002, DEV-003, DEV-013  
**OPEN_ITEMS sections**: "Code Cleanup — Immediate / Pre-Beta Blockers" (Tkinter → PyQt6, remove `window_positioning.py`, remove `position_preferences.py`)

### Rationale
§4 mandates PyQt6 as the sole GUI framework. §9 explicitly prohibits the Tkinter-era ASCII box-drawing startup format. 37+ source files use Tkinter. All must be replaced with PyQt6 equivalents before the Ph1 gate.

### Deliverables

#### Migration strategy (ordered by dependency)
Migrate bottom-up: utilities first, then dialogs, then the main window, then entrypoint.

**Step 1 — Remove Tkinter utility modules**
- `src/utils/window_positioning.py` — delete; replace all call sites with `QScreen.availableGeometry()` and `QWidget.setGeometry()` (§OPEN_ITEMS: DEV-002).
- `src/utils/dialog_utils.py` — audit; replace Tkinter dialog helpers with PyQt6 equivalents (`QMessageBox`, `QFileDialog`).
- `src/utils/error_handler.py` — audit; replace with `src/core/error.py` crash handler (M5).

**Step 2 — Remove non-canonical `src/gui/` Tkinter modules**
Delete and/or migrate logic from: `batch_operations.py`, `dialogs.py`, `enhanced_preferences.py`, `menu.py`, `menu_setup.py`, `performance_monitor_gui.py`, `progress_dialog.py`, `theme_manager.py`, `window.py`, `window_manager.py`, `auth/` sub-package (5 files), `position_preferences.py` (DEV-003).

Migration mapping:
- `window.py` + `menu.py` + `menu_setup.py` → `main_window.py` (canonical)
- `dialogs.py` + `progress_dialog.py` + `enhanced_preferences.py` → inline PyQt6 dialogs in appropriate canonical modules
- `src/gui/auth/` (login_dialog, password_change_dialog, etc.) → `src/auth/__init__.py` (M6) or removed if superseded
- `theme_manager.py` → PyQt6 stylesheet approach in `main_window.py` or `strings.py`
- `window_manager.py` + `position_preferences.py` → Qt native geometry in `main_window.py`

**Step 3 — Remove non-canonical `src/handlers/` Tkinter files**
The entire `src/handlers/` directory is **absent from the §5 architecture tree**. Each handler must be either:
- Migrated to its canonical location (e.g., partner/WP operations into `workbook.py` or the appropriate dialog in `main_window.py`), or
- Raised as a constitution amendment if the functionality requires a new canonical module.

**Step 4 — `src/main.py` rewrite**
- Remove Tkinter root window and all Tkinter widget calls.
- Instantiate `App` (from `src/core/error.py`) as the `QApplication` subclass.
- Install `sys.excepthook` = top-level crash handler.
- Run canonical startup sequence (§8.4): heal → checklist → MFA → greeting → main window.
- Conditional `devtools` import pattern (§9.1 — same pattern as `main_window.py`).

**Step 5 — `src/gui/main_window.py` — Ph1 full implementation**
- Full `QMainWindow` subclass with canonical 4-menu bar: **File | Preferences | Tools | Help** (§9.1).
- All File menu items per §9.1 canonical list (in exact canonical order).
- Enabled/disabled rules per §9.1 table implemented.
- Dev Tools conditional rendering (§9.1 — absent from production Docker image).
- Application theme (light/dark) support via `QStyleSheet` (§9, `"theme"` config key, default `"light"`).
- No hardcoded UI text — all strings from `src/utils/strings.py` (§5).
- Undo/Redo toolbar buttons present when a file is open; hidden (not grayed) when no file is open (§9).

**Step 6 — `src/gui/template_editor.py` and `src/gui/table_view.py` — Ph1 stubs**
These are implemented fully in M10 (template creation + file open). M8 only ensures the module exists as a proper PyQt6 `QWidget` subclass with the correct public interface (no Tkinter).

### Tech notes
- PyQt6 is **pinned** in `requirements.txt` (version determined in M1 compatibility review).
- Qt6 display: VNC by default (§7.1). The Ph1 Dockerfile must have the VNC integration point comment block (§7.1 Ph1 requirement), implemented in M12.
- **All UI text** must be sourced from `src/utils/strings.py`. Create all required string constants there during M8; do not hardcode any user-visible text directly in widget code.
- WCAG 2.1 AA minimum colour contrast for light and dark themes (§9 — Accessibility).
- Colour is never the sole indicator of state (§9 — Accessibility).

---

## M9 — Startup Sequence Implementation

**Feature branch**: `feature/startup-sequence`  
**CONSTITUTION**: §8.4 (Startup Integrity & Heal), §9 (startup checks), §6.6 (File Locking)  
**DEV refs**: DEV-004  
**OPEN_ITEMS sections**: "File Lock Stale Behaviour (Q6.6) — MUST FIX BEFORE BETA"

### Rationale
The canonical startup sequence (§8.4) is the first thing that runs. The §9 startup checklist must show ✅/⚠️/❌ per step. Step 5 must exist but be INTENTIONALLY SKIPPED (G-7 gate criterion).

### Canonical startup sequence (§8.4)
1. **Startup Heal** (§8.4)
2. **Startup Checklist** (§9) — displays ✅/⚠️/❌ per step
3. **MFA collection** (§10) — `perform_mfa_if_enabled()` from M6
4. **Greeting Screen** (§9) — Welcome / Welcome Back
5. **Heal Recovery Summary** (§8.4) — modal "OK"-only dialog, if any heal actions were taken
6. **Main Window** opens

### Deliverables

#### Startup Heal controller (§8.4)
Implement `run_startup_heal(config_dir: Path, templates_dir: Path, logs_dir: Path, runtime_dir: Path) -> HealLog` in `src/core/heal.py` (or a separate `HealController` class in `heal.py`):

| Condition | Action | Level |
|---|---|---|
| Required directory missing (`logs/system/`, `logs/user_actions/`) | Create silently | INFO |
| `runtime/instances/` missing | Create silently | INFO |
| `backup.config.json` missing | Generate from defaults; write via `config_writer.py` | WARNING |
| `accounts.json` missing | Raise `SecurityError`; halt startup with blocking error dialog | CRITICAL |
| Config file corrupted (JSON parse error) | Back up to `config/backup/` with format `<name>_corrupted_<YYYYMMDD_HHMMSS>.json`; restore from defaults | WARNING |
| `config/deprecation_policy.json` present | Consult for deprecated keys; offer optional review dialog | WARNING |
| Stale `.lock` file | **Silently ignored (Ph1)** — logged at DEBUG; step 5 displays ⚠️ INTENTIONALLY SKIPPED | — |
| Bundled template missing | Copy bundled template from Docker image into `/app/templates/` | INFO |
| Partial archive in `/app/templates/archive/` | Delete incomplete entries (missing paired file or zero-byte) | WARNING |
| Stale instance sentinel in `runtime/instances/` | Remove stale file | WARNING |

Pre-auth events use `system` as the username token: write to `logs/system/YYYY-MM-DD-system.log` (§6.5, §8.4). Post-auth `HealEvent` objects are buffered in `HealLog` and flushed after login.

#### Startup Checklist screen (§9)
- PyQt6 `QDialog` or `QWidget`-based screen displaying each step with ✅/⚠️/❌.
- **Step 5** ("Stale `.lock` file cleanup") is always displayed as **⚠️ INTENTIONALLY SKIPPED** (§9).
- `ENABLE_STALE_LOCK_CHECK` environment variable: read at startup; if truthy, step 5 activates (Beta enablement hook). Default: not set / falsy.
- After all steps complete, the summary line is displayed: e.g., *"Startup passed with 2 warnings and 2 recoveries."* (§9 — required element).
- **Modern PyQt6 design** — no ASCII box-drawing characters (§9 — explicit prohibition of Tkinter-era format).
- **Username prompt is embedded within the startup checklist screen** at step 6 — not a separate modal (§9 Step 6).

Steps and their §9 references:
1. Template file present in `/app/templates/` — checks `template.py` can find a `.xlsx` + `_rules.py` pair.
2. Template SHA-256 integrity check — calls `template.verify_integrity()`. Skippable if `PB_DEV_MODE=1` (§7.3).
3. Template companion `_rules.py` loadable — calls `template.load_rules()`.
4. Circular mask dependency detection — calls `workbook.startup_validate()`.
5. Stale `.lock` cleanup — **⚠️ INTENTIONALLY SKIPPED** (DEV-004; §6.6; `ENABLE_STALE_LOCK_CHECK` flag).
6. Username prompt — collects username; validates against `accounts.json`; writes to `user.config.json` via `config_writer.py`.
7. Application config files readable — attempts to read `user_<username>.config.json` and `backup.config.json`.
8. Cascade depth limit validation — calls `workbook.startup_validate()` with configured `cascade_depth_limit`.

#### Greeting Screen (§9)
- **First-time user** (`"onboarding_complete": false` or key absent): Welcome screen. User must click "OK" to confirm or "Exit".
- **Returning user** (`"onboarding_complete": true`): Welcome Back screen, suppressible via `Preferences → Startup → Show Welcome Back Screen`.
- Both variants display step progress indicator ("Step N of M — …") where M is the greeting screen's own step count (not 8) per §9.
- The exact step sequences for Welcome and Welcome Back must be defined and documented as a deliverable (Ph1 gate requirement per §OPEN_ITEMS "Greeting Screen Welcome / Welcome Back Step Sequences").
- Greeting screen appears **before** the Heal Recovery Summary (§8.4 canonical sequence step 4 before step 5).

#### Post-authentication init step (§8.4)
After MFA completes and before the Main Window opens:
- If `user_<username>.config.json` does not exist: create with defaults; log at INFO.
- If `active_config` key references a missing/renamed file: show in-app recovery dialog (§8.4).
- Flush buffered `HealLog` to per-user log file.
- If `HealLog.has_actions()`: display the Heal Recovery Summary modal with "OK" button (§8.4).

### Tech notes
- `config/deprecation_policy.json` exists (confirmed at Ph0). Its JSON schema must be read and respected during heal.
- Log file follows §6.5 JSONL format (one JSON object per line; `.log` extension). The 50-entry archive policy (§6.5) applies.
- `logs/comparisons/`, `logs/comparisons/snapshots/`, `logs/rejected_files_reports/`, `logs/user_actions/archive/`, `logs/system/archive/` are created on-demand (not at startup heal per §7.1).

---

## M10 — PyQt6 Template Editor + File Open

**Feature branch**: `feature/template-editor-fileopen`  
**CONSTITUTION**: §2.1 (Template), §2.2a (Matching File Open), §2.2b (Non-Matching Rejection), §5.1 (Mask Engine), §9.3 (File Operation Dialog Flows)  
**DEV refs**: DEV-013, DEV-015  
**OPEN_ITEMS sections**: "Ph1 Deliverables — Greeting Screen Welcome / Welcome Back Step Sequences"; "Template Integrity Verification (Q7.3)"; "Template Packaging (Q7.4 / Q7.5)"

### Rationale
Ph1 scope mandates a complete PyQt6 template editor (column/header definition + data type assignment), the Create from Template / Create from Scratch flows, and file open with §2.2a matching. The mask engine stub (M5) is the Ph1 deliverable; full enforcement activates in Ph2.

### Deliverables

#### `src/gui/template_editor.py` — complete Ph1 implementation
- `class TemplateEditor(QDialog)` — full implementation of the template creation/editing view.
- **Ph1 scope per §12**: column and header definitions, data type assignment (string/number/date/boolean per §8.1 type system).
- **Does not generate Python mask code** — masks are authored separately in `_rules.py` companion module after the table structure is saved (§2.1 / §12).
- Saves the resulting file as the canonical template (`.xlsx` + `_rules.py` pair).
- Template `.xlsx` file naming convention: `template_YYYY-MM-DD.xlsx` (§2.1).
- Companion `_rules.py` naming: `<template_name>_rules.py` (§2.1).
- Template replacement: blocks if any workbook `.lock` files are present in `/app/workbooks/` (§2.1 cross-instance check).
- Archive previous template to `/app/templates/archive/` atomically before installing new one (§2.1 archive naming + rollback on partial failure logic).
- Orphan detection before install (§2.1 orphan-detection logic).
- `template_update.sentinel` file written to `/app/templates/` after successful install (§2.1 cross-instance notification).
- Template SHA-256 checksum: during Ph1 development, `PB_DEV_MODE=1` skips the integrity check at step 2 (§7.3 developer workaround). The packaging step itself is a deferred OPEN_ITEM (§OPEN_ITEMS "Template Packaging").

#### `src/gui/table_view.py` — complete Ph1 implementation
- `class TableView(QTableWidget)` — editable table widget with:
  - In-cell editing triggered on double-click or F2.
  - Mask engine fires on Tab, Enter, arrow keys, mouse-click within app (§5.1).
  - Escape cancels the in-progress edit; value restored to pre-edit state; mask engine does not fire (§5.1).
  - Save toolbar button (and Ctrl+S) implicitly commits the in-progress edit before saving (§5.1 exception to toolbar=cancel rule).
  - Recent-change highlighting (§9): gradient fade for last N distinct edited cells (default depth 3; configurable via `change_highlight.depth`).
  - Display precision: 2 decimal places for numeric non-mask-target cells (§P-2 default).

#### File open flow — `src/core/workbook.py` + `src/gui/main_window.py`
Implement the authoritative file-open sequence from §9.3 Open:
1. File picker restricted to `/app/workbooks/` (`QFileDialog` with appropriate directory constraint).
2. Load into memory (openpyxl — **not** pandas for file-open loading; §4 pandas restriction).
3. Checksum evaluation (§11): compare `ProjectBudgetinator!B2` against freshly computed checksum. Prompt to re-baseline if mismatch.
4. Structural validation (§2.2a): sheet names, column headers, column order, data types. If mismatch → §2.2b dialog.
5. Auto-create `ProjectBudgetinator` sheet if absent (§2.2a): write backup **before** auto-creation (§8.5); fail-abort if sheet write fails.
6. Automatic backup on file open (§8.5) via `backup_service.py` through `centralized_file_operations.py`. Fail = abort.
7. Open for editing: acquire `.lock` file (§6.6 JSON format: `locked_at`, `instance_uuid`, `username`), initialise undo stack.

#### §2.2b mismatch dialog
- PyQt6 `QDialog` displaying: which sheet names differ, which headers are missing/unexpected, column order errors, type-mismatch details.
- Structural mismatches shown first; type mismatches below (§2.2b ordering rule).
- Two buttons: **Review** (closes dialog after reading — no drill-down; dialog IS the review) and **Cancel**.
- Optional **Export JSON** button: exports full mismatch report to `/app/logs/rejected_files_reports/` or prompts for path depending on `mismatch_export_mode` setting (§2.2b, §9.2).
- Report export uses pandas for JSON preparation (§4 — pandas permitted for mismatch report generation).

#### Partner registry + WP scan (§2.2a)
On every file open, populate partner registry and WP count:
- Partner sheets: regex `^P(\d+)\s` (§2.2a — full-integer extraction).
- WP scan: left-to-right positive integers stopping at `"Total"`, `"Sum"` (case-insensitive) or first non-integer (§2.2a WP scan algorithm).
- Cache results in memory for the file-open session; clear on file close (§2.2a).

#### File menu dialog flows (§9.3)
Implement canonical flows for:
- **Open** (above)
- **Backup** (§9.3 Backup — versioned backup dialog)
- **Clone** (§9.3 Clone — source picker + destination edit; file extension locked to `.xlsx`)
- **Compare** (§9.3 Compare — 2–3 files; reference file assignment; comparison JSON to `logs/comparisons/`)
- **Create from Template** (§9.3 — multi-location picker `/app/templates/` + `/app/workbooks/`)
- **Create from Scratch** (§9.3 — modal warning before creating; no re-openable file; extension locked to `.xlsx`)
- **Add/Edit/Delete Partner** (§9.3 — combined `P<number> <acronym>` entry; P1 undeletable; collision detection on numeric part)
- **Add/Edit/Delete Work Package** (§9.3 — "Change to" target count; hard-block ≤0; confirmable warning for non-zero deletions)
- **Restore** (§9.3 — newest-first list; pre-restore backup; abort if pre-restore backup fails)

### Tech notes  
- pandas usage in M10 is **limited to mismatch report generation and comparison log preparation** (§4 Ph1 restriction). All file-open loading uses openpyxl directly.
- `.lock` file JSON fields: `locked_at` (ISO 8601), `instance_uuid` (uuid4), `username` (§6.6). No PID field.
- The `ProjectBudgetinator` sheet is created in workbook files only; template files do not get this sheet (§2.2a note).
- `Create from Scratch` files must show the modal warning about not being re-openable before writing (§9.3).

---

## M11 — Ph1 Documentation Deliverables

**Feature branch**: `feature/ph1-docs`  
**CONSTITUTION**: §2.1, §2.3, §6.5, §7.3, §14.2  
**DEV refs**: DEV-015  
**OPEN_ITEMS sections**: "Ph1 Deliverables — Pending Creation (Identified 2026-03-23)" (all subsections); "docs/error_codes.md Registry (Q6.3)"; "Default Template Specification (§2.1)"; "Partner / Work-Package JSON Schema (§2.3)"; "`requirements-build.txt` (§14.2)"

### Deliverables

#### `docs/default_template_spec.md` (§2.1)
- Living specification describing the default template structure.
- Must include: sheet names, column layout (header names, order), data types per column, at least one WP column, P1 (Coordinator) sheet structure.
- Minimal version acceptable at Ph1; may evolve in subsequent phases (§2.1 — "minimal version of the spec must exist at Ph1...may evolve afterward").
- Must not contradict §2.1 or §2.2a (template matching rules).

#### `docs/specs/partner_wp_schema.json` (§2.3)
- JSON Schema for partner records and work-package records.
- Must include: `username`, field names, data types, cell addresses (e.g., `"D2:E2"`), validation rules, any fields marked formula-pending with `// TODO`.
- §2.3: "the authoritative source for field names, data types, cell addresses, validation rules, and any fields marked formula-pending."
- `docs/specs/` directory must be created if it does not already exist.
- Schema must be valid JSON (parseable without errors).

#### `docs/template_packaging_guide.md` (§7.3)
- Documents the template packaging process: how to compute the SHA-256 checksum, the checksum cell address (`_TemplateMetadata` sheet, cell A1 — authoritative per §7.3), and the rule that checksum covers the complete file content excluding `_TemplateMetadata`.
- Must note `PB_DEV_MODE=1` as the Ph1 developer workaround for bypassing the integrity check.
- Must note the known gap: templates saved via the in-app editor before packaging is implemented will need this workaround (§7.3).
- Must not contradict §7.3 (CONSTITUTION.md governs if discrepancy arises).

#### `docs/error_codes.md` (§6.5, G-6 gate criterion)
- Registry of all `ERR-NNNN` codes assigned anywhere in the codebase.
- Each entry requires 5 fields (§6.5): `code`, `description`, `trigger_condition`, `user_facing_message`, `severity`.
- Codes start at `ERR-0001`, are open-ended (§6.5).
- No code may be assigned in code without a corresponding registry entry.
- This file is a **hard gate criterion** (G-6): the gate cannot pass without it.
- Minimum entries at Ph1 gate = one entry per `ERR-NNNN` code assigned in M3–M10.

#### `requirements-build.txt` (§14.2)
- Pin exactly: `PyInstaller==6.14.1` and `Briefcase==0.3.23` (§4 pinned versions).
- Must exist before the Ph1 gate; creation triggers the two-layer Docker enforcement (§4): these tools are absent from `requirements.txt` and the `.dockerignore` excludes `dist/`, `build/`, `.spec`.
- Verify `dist/`, `build/`, `.spec` are in `.dockerignore`; add if missing.

#### Greeting screen step sequences (§9 — OPEN_ITEMS "Greeting Screen Welcome / Welcome Back Step Sequences")
- Document the exact step sequences for both the Welcome (first-time) and Welcome Back (returning) greeting screen variants in `docs/` (e.g., `docs/greeting_screen_spec.md` or inline in `docs/OPEN_ITEMS.md`).
- M is the greeting screen's own step count; define it and lock it before the gate.
- Close the OPEN_ITEM entry ("Greeting Screen Welcome / Welcome Back Step Sequences") by marking it `[x]` in `docs/OPEN_ITEMS.md`.

### Tech notes
- `docs/error_codes.md` should be created **before** any ERR-NNNN codes are assigned in code (§6.5 rule: "assigning a code without registering it is not permitted"). Practically, create the file at the start of M11 with a template structure, then backfill all codes assigned during M3–M10.
- `partner_wp_schema.json` must be a standalone parseable JSON file (no JavaScript comments in production version).

---

## M12 — Docker Hardening + Build Reproducibility

**Feature branch**: `feature/docker-hardening`  
**CONSTITUTION**: §7.1 (Container Requirements), §7.2 (Build Reproducibility), §7.3 (Template Integrity)  
**OPEN_ITEMS sections**: "Docker Environment — Deferred"; "Dockerfile Build Checksum Implementation (Q7.4) — DEFERRED"; "CVE Scanning Tool — TBD"

### Deliverables

#### `Dockerfile` — Ph1 complete implementation
- Base image pinned by SHA-256 digest (§7.2): `FROM python:3.12-slim@sha256:<digest>`.
  Obtain the digest from Docker Hub at build time (`docker pull python:3.12-slim` then `docker inspect --format='{{index .RepoDigests 0}}'`). Commit the exact digest.
- Non-root user `appuser` created without `--uid` or `--gid` flags in the Dockerfile (§7.1); UID/GID controlled via `docker-compose.yml user:` field only.
- `--no-install-recommends` flag on all `apt-get install` calls (§10).
- Install `requirements.txt` only (`requirements-dev.txt` and `requirements-build.txt` are explicitly excluded).
- VNC integration point: a clearly labelled **commented block** inserted at the display layer (§7.1 Ph1 requirement):
  ```dockerfile
  # VNC INTEGRATION POINT: install and configure VNC server here
  # Deferred decision: TigerVNC / x11vnc / Xvfb+x11vnc
  # See docs/OPEN_ITEMS.md "VNC Implementation Stack (Q7.1)"
  # No packages, ENV vars, or multi-stage stages are added in Ph1.
  ```
- `devtools.py` excluded via `.dockerignore` (§P-10); verify `.dockerignore` contains `src/devtools.py`.
- Docker volumes in `docker-compose.yml`: `/app/workbooks`, `/app/config`, `/app/logs`, `/app/backups`, `/app/templates`, `/app/runtime` (§7.1).
- `docker-compose.yml` default: `user: "1000:1000"` (§7.1).
- `ENABLE_STALE_LOCK_CHECK` environment variable in `docker-compose.yml` set to empty/false (§9 step 5 transition mechanism).
- `PB_DEV_MODE` environment variable in `docker-compose.yml` left unset for production; set `PB_DEV_MODE=1` in a separate `docker-compose.dev.yml` override for development use.

#### Build-time checksum validation step (§7.2 — now a Ph1 deliverable)
The `Dockerfile` `RUN` step must verify the source archive SHA-256:
```dockerfile
ARG SRC_ARCHIVE_SHA256
COPY src/ /app/src/
RUN echo "${SRC_ARCHIVE_SHA256}  /tmp/src_archive.tar.gz" | sha256sum -c -
```
The checksum is computed externally before `docker build` and injected via `--build-arg SRC_ARCHIVE_SHA256=<value>`. A helper script or `Makefile` target should compute the source tarball and pass the checksum.

#### `scripts/init.py` — verify Ph1 state
- Creates all required host directories (§7.3).
- Seeds `admin` and `dev` accounts in `accounts.json` with Argon2id-hashed passwords (§7.3). Both `mfa_secret` and `registered_email` seeded as `null` (§7.1 — pre-initialization state); accounts are locked until first-run initialisation.
- Does not support account deletion (§8.3 — CLI create only; deletion is admin UI only).

### Tech notes
- `.dockerignore` must exclude: `docs/`, `tests/`, `src/devtools.py`, `dist/`, `build/`, `.spec`, `*.pyc`, `__pycache__/`, `.git/`, `runtime/` (§P-10 and §7.2).
- No connection to external networks during `docker build` beyond `pip install` (reproducibility).
- The build-time checksum validation step replaces the "deferred" note from OPEN_ITEMS; it is now a Ph1 deliverable per §7.2.

---

## M13 — Gate Verification

**Feature branch**: `feature/ph1-gate`  
**CONSTITUTION**: §6.2, §6.3, §6.4, §12  
**OPEN_ITEMS sections**: all  

### Rationale
M13 is the final verification milestone before the gate tag is applied. No new features are implemented; work is limited to achieving gate criteria G-1 through G-8.

### Deliverables

#### G-2 — Static analysis clean pass
```
python run_static_analysis.py --phase-gate
```
Must return exit code 0 with:
- mypy: 0 errors (strict=True per `mypy.ini`).
- pylint: score ≥ 9.0/10.
- flake8: 0 errors.
- bandit: 0 HIGH findings; **0 MEDIUM findings** (MEDIUM is blocking at phase-gate mode per §6.3).

All suppressions (`# noqa`, `# type: ignore`, `# pylint: disable`) must have an inline explanatory comment (§6.3).

#### G-4 — 80% branch coverage
```
pytest --cov=src --cov-branch --cov-report=term-missing
```
Minimum 80% branch coverage across the entire `src/` codebase. The mask engine stub (`mask_engine.py`) must individually meet 80% branch coverage (§12 explicit requirement for the stub). Tests are located in `tests/` mirroring the `src/` package structure (e.g., `tests/core/test_workbook.py`, `tests/validation/test_rules.py` per §5 architecture note).

Key test areas required at Ph1:
- `tests/core/test_mask_engine.py` — 80% branch coverage on the stub (§12).
- `tests/core/test_workbook.py` — file open sequence, backup-on-open, ProjectBudgetinator auto-create.
- `tests/core/test_template.py` — SHA-256 verification, companion rules loading.
- `tests/core/test_heal.py` — all heal conditions in §8.4 table.
- `tests/validation/test_rules.py` — `BaseRule`, `SUM_TOLERANCE`, schema validation.
- `tests/config/test_config_reader.py` — accounts.json read, user config read, missing accounts.json → SecurityError.
- `tests/exceptions/test_exceptions.py` — hierarchy, short-form import.
- `tests/integration/test_production_imports.py` — **G-8 gate test**: imports every module in `src/` without `devtools.py` present; ensures no `ImportError` from direct `devtools` imports.

#### G-5 — Google-style docstrings on all `src/` and `scripts/` callables
Audit every function, method, class in `src/` and `scripts/init.py`. Module-level constants excluded. Test modules **exempt at Ph1** (Ph2 gate requirement). Use mypy + pylint docstring enforcement to identify missing docstrings. Complex APIs (mask, validation, config, template, error subsystems) must include usage examples (§6.4 usage-example rule).

#### G-6 — `docs/error_codes.md` complete (created in M11; verified in M13)
Every `ERR-NNNN` code in the codebase must appear in the registry. Run a grep scan:
```
grep -r "ERR-[0-9]" src/ scripts/ | grep -oP "ERR-\d+" | sort -u
```
Verify each result has a corresponding entry in `docs/error_codes.md` with all 5 fields.

#### G-7 — Startup checklist step 5 gate check
Confirm:
- Step 5 (`ENABLE_STALE_LOCK_CHECK`) is present in the startup checklist UI.
- It displays as ⚠️ INTENTIONALLY SKIPPED.
- `ENABLE_STALE_LOCK_CHECK` is defined in `docker-compose.yml` (even if set to empty).

#### G-8 — Production Docker import test
Test `tests/integration/test_production_imports.py`:
```python
import pkgutil, importlib, src
for importer, modname, ispkg in pkgutil.walk_packages(src.__path__, prefix="src."):
    importlib.import_module(modname)   # must not raise ImportError
```
This test must pass when run inside a Docker container built **without** `src/devtools.py` (i.e., the production image).

#### Gate merge and tag (§6.1, §6.8)
When all G-1 through G-8 pass:
1. Merge `feature/ph1-gate` into `develop` (§6.7 checklist noted in commit message).
2. Merge `develop` into `master` (three-condition merge gate per §6.1: static analysis clean, ≥80% coverage, tag applied).
3. Apply git tag `v0.1.0-alpha.2`.
4. Tag commit message body records: `Reviewed: §6.7 checklist passed. G-1 through G-8 all verified.`

---

## Appendix A — §5 Architecture Tree (Reference)

The following is the Ph1-complete §5 canonical tree. Every file listed must exist after Ph1.

```
src/
├── main.py                            # PyQt6 App init; sys.excepthook; startup sequence
├── version.py                         # __version__ = "0.1.0-alpha.2"; __schema__
├── devtools.py                        # DEV ONLY — excluded from production Docker
├── core/
│   ├── template.py                    # Template load, integrity check, rules load
│   ├── workbook.py                    # Sole in-memory state owner; file-open sequence
│   ├── mask_engine.py                 # Ph1 functional passthrough stub
│   ├── error.py                       # App(QApplication) notify override; crash dialog
│   └── heal.py                        # HealEvent, HealLog, HealController
├── gui/
│   ├── main_window.py                 # QMainWindow; 4-menu bar; conditional devtools
│   ├── template_editor.py             # Template create/edit view
│   └── table_view.py                  # Editable QTableWidget
├── validation/
│   ├── __init__.py
│   ├── schema_validator.py            # Template conformance checks
│   ├── input_validator.py             # Field-level plausibility checks
│   └── rules.py                       # BaseRule; SUM_TOLERANCE = 0.01
├── services/
│   └── backup_service.py              # Versioned backup management
├── db/
│   ├── __init__.py                    # Empty
│   ├── connection.py                  # Ph1 stub; all methods raise NotImplementedError
│   ├── schema.py                      # Ph1 stub; all methods raise NotImplementedError
│   └── audit_repository.py            # Ph1 stub; all methods raise NotImplementedError
├── auth/
│   └── __init__.py                    # Username prompt; perform_mfa_if_enabled()
├── config/
│   ├── config_reader.py               # Read/deserialise config JSON
│   ├── config_writer.py               # Write config atomically
│   └── defaults.py                    # DEFAULTS dict; all §9.2 keys with defaults
├── exceptions/
│   ├── __init__.py                    # Re-export all 9 exception classes
│   └── exceptions.py                  # 9-class hierarchy
└── utils/
    ├── centralized_file_operations.py # THE canonical file I/O module
    ├── logging_config.py              # JSON logging init (handlers, format)
    └── strings.py                     # All user-visible string constants

scripts/
└── init.py                            # First-run CLI: create dirs, seed accounts

tests/                                 # mirrors src/ package structure
├── core/
├── gui/
├── validation/
├── services/
├── db/
├── auth/
├── config/
├── exceptions/
├── utils/
└── integration/
    └── test_production_imports.py     # G-8 gate test

config/                                # Runtime config files (Docker volume /app/config)
├── backup.config.json
├── deprecation_policy.json            ← Ph0 deliverable (already exists)
├── accounts.json                      ← seeded by scripts/init.py

runtime/
└── instances/                         # Per-instance registration files (.gitkeep)

docs/
├── CONSTITUTION.md
├── deviations.md
├── OPEN_ITEMS.md
├── IMPLEMENTATION_PLAN_PH1.md         ← this document
├── error_codes.md                     ← M11 deliverable (G-6 gate criterion)
├── default_template_spec.md           ← M11 deliverable
├── template_packaging_guide.md        ← M11 deliverable
├── greeting_screen_spec.md            ← M11 deliverable (or inline in OPEN_ITEMS)
└── specs/
    └── partner_wp_schema.json         ← M11 deliverable
```

---

## Appendix B — Config Keys Reference (§9.2)

All keys must be present in `src/config/defaults.py` with the values below.

| Key | Default | Type |
|---|---|---|
| `theme` | `"light"` | str |
| `startup_verbose` | `true` | bool |
| `show_welcome_back` | `true` | bool |
| `active_config` | `""` | str (self-referential filename) |
| `default_open_path` | `""` | str |
| `default_save_path` | `""` | str |
| `change_highlight.enabled` | `true` | bool |
| `change_highlight.depth` | `3` | int |
| `undo_depth` | `10` | int |
| `cascade_depth_limit` | `5` | int |
| `lock_timeout` | `30` | int (minutes) |
| `journal_session_count` | `0` | int |
| `language` | `"en"` | str (ISO 639-1) |
| `mismatch_export_mode` | `"always_ask"` | str |
| `onboarding_complete` | `false` | bool |

---

## Appendix C — Deviations Summary for Ph1

All open deviations that must be resolved (status changed to `resolved`) before the Ph1 gate:

| DEV# | Description | Resolved by |
|---|---|---|
| DEV-001 | Tkinter across source tree | M8 |
| DEV-002 | `window_positioning.py` not in §5 tree | M8 |
| DEV-003 | `position_preferences.py` not in §5 tree | M8 |
| DEV-005 | `src/exceptions/` structure mismatch | M3 |
| DEV-008 | `src/config/` non-canonical structure | M4 |
| DEV-009 | `src/core/` non-canonical structure | M5 |
| DEV-010 | `src/auth/` extra modules | M6 |
| DEV-011 | `src/services/` non-canonical | M7 |
| DEV-012 | `src/database/` → `src/db/` | M7 |
| DEV-013 | `src/gui/` missing canonical modules | M8 |
| DEV-014 | `src/validation/` flat file | M7 |
| DEV-015 | Multiple Ph1 deliverable docs absent | M11 |

**DEV-004** (stale `.lock` detection) remains `open` at the Ph1 gate; it is a Beta blocker but not a Ph1 gate blocker per §12 and §6.6.
