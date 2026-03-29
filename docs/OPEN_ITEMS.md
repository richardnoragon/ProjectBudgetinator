# ProjectBudgetinator — Open Items & Deferred Decisions

Decisions deferred during the Constitution ratification review (2026-03-12 through 2026-03-13).
Each item must be resolved and the Constitution updated before the relevant Phase gate.

> **Current phase: Ph2 (active as of 2026-03-25).**
> Ph1 gate passed; `v0.1.0-alpha.2` tagged on `master`. All Ph1 tasks are complete or deferred.
> Items not resolved during Ph1 have been deferred and remain open in this document.
> Ph2 work begins on the `develop` branch.

---

## ✅ HIGH PRIORITY — Ph1 Gate Items (RESOLVED 2026-03-25)

### Python EOL Migration (Q4.1 / Q7.1) — HIGH PRIORITY
- [x] **[DONE M1 — 2026-03-24]** Migrated from Python 3.8 to Python 3.12.
  - `pyproject.toml` `requires-python` updated to `">=3.12"`.
  - `mypy.ini` `python_version` updated to `3.12`.
  - `Dockerfile` base image updated to `python:3.12-slim@sha256:3d5ed973e45820f5ba5e46bd065bd88b3a504ff0724d85980dcd05eab361fcf4`.
  - Full static analysis re-run post-migration (M1.7).
  - See `docs/python312_compat_review.md` for full audit.

### Python Dependency Version Policy (Q4.3 / Q4.1) — HIGH PRIORITY
- [x] **[DONE M1 — 2026-03-24]** All key dependencies pinned to exact versions under Python 3.12.
  - Breaking-change response policy: update pins at each phase gate; review changelogs
    for `pandas`, `PyQt6`, and `openpyxl` before upgrading.
  - Pandas 2.x: `DataFrame.append()` removed; use `pd.concat()`. Pandas 3.x in use.
  - Versions locked in `requirements.txt` via `pip install` + `pip freeze`.
  - Dependency version review scheduled at each phase gate.
  - See `docs/python312_compat_review.md` for full version table.

---

## Code Cleanup — Immediate / Pre-Beta Blockers

- [x] **[DONE 2026-03-13]** Canonical file I/O module is `src/utils/centralized_file_operations.py`.
      `src/services/file_service.py` has been removed. `src/main.py` references updated.
      (Reversal of the 2026-03-12 decision that briefly made `file_service.py` canonical.)
- [ ] **[CODE]** **Tkinter → PyQt6 full GUI migration** (large task — plan as Ph1 milestone).
      Affected files (minimum): `src/devtools.py`, `src/preferences.py`, `src/validation.py`,
      `src/core/preferences.py`, `src/core/project.py`, `src/core/initialize.py`,
      `src/gui/batch_operations.py`, `src/gui/enhanced_preferences.py`, `src/gui/menu.py`,
      `src/gui/menu_setup.py`, `src/gui/performance_monitor_gui.py`, `src/gui/position_preferences.py`,
      `src/gui/window.py`, `src/main.py` (root window and all widget calls), plus any handlers.
      Each Tkinter widget must be replaced with its PyQt6 equivalent.
      Suggested approach: migrate one module at a time, starting with `main_window.py` (new).
      *(Cross-reference: `docs/deviations.md` — **DEV-001**)*
- [ ] **[CODE]** Remove `src/utils/window_positioning.py` as part of the Tkinter migration above.
      Replace all call sites (`src/main.py`, `src/devtools.py`, `src/gui/position_preferences.py`)
      with Qt6 native geometry (`QScreen.availableGeometry()`, `QWidget.setGeometry()`).
      *(Cross-reference: `docs/deviations.md` — **DEV-002**)*
- [ ] **[CODE]** Remove `src/gui/position_preferences.py` (Tkinter-specific window positioning dialog).
      Replace with a PyQt6 preferences dialog.
      *(Cross-reference: `docs/deviations.md` — **DEV-003**)*
- [ ] **[CODE]** Remove `src/core/data_model.py` if it exists.
      `src/core/workbook.py` is the sole owner of in-memory state.

---

## Architecture — Deferred Decisions

### Auth & User Identification (Q5.4) — UPDATED
- [x] **Decision: username + locally hashed password (Argon2id).** Ph1 stub returns
  success immediately; full Argon2id implementation is a Ph2 deliverable. Admin and
  dev accounts created at install; regular users set username at startup via dialog.
  `perform_mfa_if_enabled(mfa_secret)` implemented in `src/auth/__init__.py` as Ph1
  passthrough (returns `True` whether `mfa_secret` is null or non-null). Resolved in M6.

### Template Rules — Who Creates Them? (Q3.2) — NEW DEFERRED
- [ ] Define who is responsible for authoring the Python rules module that accompanies
  each template package (mask rules, validation rules, plausibility checks).
  Options: developer only, a power-user admin tool, or a declarative YAML/JSON config
  parsed at runtime. Add result to Section 5 / P-3.

### Strings / i18n Module (Q5.5)
- [x] **[DONE 2026-03-13]** `src/utils/strings.py` confirmed. Added to architecture tree in
  Section 5. Simple Python constants module (no gettext for now).

### Logging Configuration Module (Q5.1)
- [x] **[DONE 2026-03-13]** `src/utils/logging_config.py` added to architecture tree.
  Responsible for JSON logging initialisation (handlers, format). Added to §5.

### First-Run CLI Setup Script (Q5.2 / Q7.3)
- [x] **[DONE 2026-03-13]** `scripts/init.py` added to architecture tree at project root.
  Creates admin/dev accounts, host directories, and correct permissions before Docker
  Compose starts. Added to §5 tree and §7.3.

### Export & Reporting Services (Q5.3)
- [x] **[DONE 2026-03-13]** `export_service.py` and `reporting_service.py` confirmed as
  planned for future phases. Noted as placeholder in `services/` tree in §5.

### Escape Key / Undo Command Pattern (Q5.4)
- [x] **[DONE 2026-03-13]** Escape cancels in-progress edit without firing mask engine.
  Undo uses **Command Pattern**: `EditCommand` with `cascade_snapshot`; Ctrl+Z restores
  from snapshot directly (mask engine does NOT re-fire). Documented in §5.1.

---

## Docker Environment — Deferred

### Display Method (Q3.5 / Q7.1)
- [x] **[DONE 2026-03-13]** VNC is the default display method. noVNC (browser-based)
  is available as an alternative. Documented in §7.1 and §P-4 of the Constitution.

### Docker Volume Permissions for Linux Hosts (Q7.2)
- [x] **[DONE 2026-03-13]** `appuser` UID/GID is **configurable** at runtime via the
  `user:` field in `docker-compose.yml` (not hardcoded in `Dockerfile`). Updated §7.3.

### Minimum Docker Engine / Compose Version (Q4.2)
- [x] **[DONE 2026-03-13]** Minimum: **Docker Engine ≥ 23.0** + **Compose V2 ≥ 2.17**.
  Added to §7.1 and §4 Technology Stack table.

### Template Integrity Verification (Q7.3)
- [x] **[DONE 2026-03-13]** SHA-256 checksum stored in `_metadata` sheet, verified on
  every load and startup. Added as §7.3 in the Constitution.

### Dockerfile Build Checksum Implementation (Q7.4) — DEFERRED
- [ ] Implement the actual build-time checksum validation step in the `Dockerfile`.
  Scope defined (base image digest + `requirements.txt` + source archive).
  Implement at Ph1/Ph2 transition.

### Template Packaging (Q7.4 / Q7.5) — DEFERRED
- [ ] Implement the template packaging step: compute SHA-256 checksum of the template
  `.xlsx` file and store it in the `_metadata` sheet. Define who runs this step:
  developer CLI script, CI, or in-app on template save. Create `tools/package_template.py`
  or equivalent.

### Template Checksum vs Save-Cycle (Q7.5) — DEFERRED
- [ ] The mask engine may re-write formula cells on save, changing the file bytes
  and invalidating the stored checksum. Clarify: the checksum covers the **template
  file** only (not user workbooks), and the template is re-checksummed whenever the
  developer re-packages it. User workbooks do not have integrity checksums at this time.

### CVE Scanning Tool — TBD
- [ ] Choose and configure the Docker image CVE scanner (Trivy recommended).
  Must be in place before any **out-of-house Beta test**. Add to pipeline.

---

### Text / String Zero vs Empty (Q8.1)
- [x] **[DONE 2026-03-13]** Empty text/string fields are stored as `None` (empty Excel cell).
  Updated §8.1 table in the Constitution.

### Integer vs Float Storage (Q8.2)
- [x] **[DONE 2026-03-13]** All numeric fields stored as `float`. Updated §8.1 and added note.

### Float Equality Tolerance for Sum Constraints (Q8.3)
- [x] **[DONE 2026-03-13]** Tolerance is **±0.01** (global constant). May only be changed
  in developer mode; any change must be logged to the audit trail. Updated §8.2.

### Soft Warning vs Hard Block Distinction (Q8.4)
- [x] **[DONE 2026-03-13]** Defined in §8.2 (both rounds):
  - **Soft warning**: value IS accepted into the data model; user confirms to proceed.
  - **Hard block**: value is invalid; user must correct before the edit is committed.

### Audit Trail — User Field (Q8.5)
- [x] **[DONE 2026-03-13]** The `user` field is the **login username** set via startup
  dialog. Admin + dev accounts created at install. Users cannot edit without an account.
  Updated §8.3 of the Constitution.

### Audit Trail — Retention Policy (Q8.6)
- [x] **[DONE 2026-03-13]** Journal automatically **archived after 50 sessions**.
  Archived files retained in `logs/user_actions/archive/`. Updated §8.3.

### Data Integrity — Deferred Re-Ask Items
- [x] **[DONE 2026-03-13 (4th round)]** **Q8.1 date fields**: Storage type confirmed as
  `datetime.date`. GUI display format: `YYYY-MM-DD` (ISO 8601). Added date row to §8.1 table.
- [x] **[DONE 2026-03-13 (4th round)]** **Q8.2/Q8.3 "externally" wording**: Replaced with
  "until the user corrects the file in an external tool" (§2.2a) and examples added to §8.2.

---

### Data Integrity — 4th Round Resolved
- [x] **[DONE 2026-03-13 (4th round)]** **Audit trail native types**: `old_value`/`new_value`
  use native JSON types (numbers as JSON numbers, booleans as `true`/`false`, dates as
  ISO 8601 strings). Updated §8.3.
- [x] **[DONE 2026-03-13 (4th round)]** **Archive mechanic**: journal file is moved/renamed
  to `logs/user_actions/archive/`; new file starts. User can trigger Manual Cleanup from
  settings (deletes all archive files, keeps current). Updated §8.3.
- [x] **[DONE 2026-03-13 (4th round)]** **Startup check step 5**: displayed as
  **⚠️ INTENTIONALLY SKIPPED** until stale-lock feature is implemented. Updated §9.
- [x] **[DONE 2026-03-13 (4th round)]** **Username in audit trail**: internal-only,
  no special encryption beyond file-system permissions. Noted in §10.
- [x] **[DONE 2026-03-13 (4th round)]** **Bandit severity tiers**: HIGH = always blocking;
  MEDIUM = advisory dev / blocking at phase gates; LOW = informational. Updated §10.

### Onboarding Flow (Q3.1) — Partially Resolved
- [x] **[DONE 2026-03-13 (4th round)]** Onboarding state is stored as
  `"onboarding_complete": false` in `config/user.config.json`. Updated §P-1.
- [ ] Remaining design details still needed:
  - Welcome screen → directory creation → first template selection or creation.
  - Define skip/defer behaviour (can the user postpone onboarding?).
  - Add an onboarding module to the architecture tree in Section 5.

### Undo Stack Depth (Q9.1)
- [x] **[DONE 2026-03-13]** Configurable per user. Default: **10 steps**. Max: 100.
  Warning shown if depth > 50. Updated §9.
  If config value > 100 (e.g., from direct file edit): **warn user + silently cap at 100**.

### Undo Scope for Mask-Triggered Changes (Q9.1)
- [x] **[DONE 2026-03-13]** Option **(b)**: user edit + all mask-triggered downstream
  changes undone atomically as a single step (Ctrl+Z). Updated §9.

### Undo Session Boundary (Q9.2)
- [x] **[DONE 2026-03-13]** Undo history is cleared on **file close**. Updated §9.

---

## Compliance — Resolved

### GDPR / DSA Compliance (P-8) — RESOLVED
- [x] **[DONE 2026-03-13 (4th round)]** P-8 renamed to **GDPR Compliance**. "European
  Digital Services Act" replaced with "General Data Protection Regulation (GDPR)".
  Updated §P-8 of the Constitution.

---

## Security — Resolved

### Hash Algorithm for User Profiles (Q10.1 / Q10.2)
- [x] **[DONE 2026-03-13]** **Argon2id is the sole approved hashing algorithm.**
  Updated §10 of the Constitution.

---

## Development Process — Partially Resolved

### Self-Review Process (Q6.1) — Partially Resolved
- [x] **[DONE 2026-03-13 (4th round)]** **Pre-Ph1**: free-form AI pair review (developer
  + AI review diff together, no fixed checklist). Noted in §6.1.
- [ ] **Post-Ph1**: formal AI-assisted checklist to be defined at the Ph1 gate.

### Coverage Metric and Threshold (Q6.2)
- [x] **[DONE 2026-03-13]** **Branch coverage**. 80% branch coverage is the minimum.
- [x] **[DONE 2026-03-13 (4th round)]** Coverage required from **Ph1** (not Ph2).
  Updated §6.2 of the Constitution.

### File Lock Stale Behaviour (Q6.6) — MUST FIX BEFORE BETA
- [ ] Stale `.lock` files are currently **silently ignored**. This is a known gap
  documented in §6.6. Implement proper stale-lock cleanup before the Beta release.
  `lock_timeout` setting is prepared in `config/user.config.json` but not yet active.
  *(Cross-reference: `docs/deviations.md` — **DEV-004**)*

### Version Sync Tooling (Q11.1)
- [x] **[DONE 2026-03-13]** **bumpver** confirmed. Added to §11 of the Constitution.
  Configure `[tool.bumpver]` in `pyproject.toml` and document usage.

### Release Phase Label Progression (Q11.1)
- [x] **[DONE 2026-03-13]** Named release-phase progression confirmed as:
  **`alpha` → `beta` → `rc1` → `release`**. The `-pre-beta` suffix in the current
  version string (`v0.1.0-pre-beta`) is a development-stage marker, not a formal
  phase in that list. Updated §11 of the Constitution.

---

## Phase Definitions — Resolved

### Phase 4 Regression Suite Criteria (Q12.2)
- [x] **[DONE 2026-03-13]** Full regression suite = **80% branch coverage**.
  Updated Ph4 gate in §12 of the Constitution.

### Phase 4 Reporting Scope (Q12.3)
- [x] **[DONE 2026-03-13]** Ph4 scope is **standard reporting** (not SOTA).
  Updated Ph4 scope in §12 of the Constitution.

## Phase + Versioning — Resolved (4th Round)

### Version Increment Trigger (Q11.2)
- [x] **[DONE 2026-03-13 (4th round)]** MINOR increments after a **meaningful feature
  milestone** is completed (not necessarily at a phase gate). Updated §11.

### Breaking Schema Change Versioning (Q11.3)
- [x] **[DONE 2026-03-13 (4th round)]** At `0.x.x`, a breaking schema change increments
  **MINOR** (e.g., `0.1.0` → `0.2.0`). MAJOR stays at `0` until first stable release.
  Updated §11.

### _metadata Write-Protection in Excel (Q11.4)
- [x] **[UPDATED 2026-03-13 (5th round)]** If user saves `.xlsx` directly in Excel, the
  application **prompts the user** to confirm before re-baselining the checksum on next
  open. Upon confirmation, the checksum is updated. Treated as normal workflow, not a
  security event. The `_metadata` sheet is `xlSheetHidden` during dev phases and
  `xlSheetVeryHidden` during release phases. Updated §11.

### Pre-Release Suffix Rule (Q11.1)
- [x] **[DONE 2026-03-13 (4th round)]** Only the pre-release suffix changes at phase
  transitions (not the MAJOR.MINOR.PATCH). Example added: `0.1.0-alpha.1` →
  `0.1.0-alpha.2` → `0.1.0-beta` → `0.1.0-rc.1` → `0.1.0`. Updated §11.

### Phase Gate Criteria (Q12.1–Q12.6) — Resolved
- [x] **[UPDATED 2026-03-13 (5th round)]** Ph1 gate: **80% branch coverage** + startup
  integrity check sequence + Google-style docstrings on **entire codebase** (all public
  and private functions/classes). Updated §12.
- [x] **[DONE 2026-03-13 (4th round)]** Ph2 gate: all mask rules exercised by tests,
  mismatch report export tested. Updated §12.
- [x] **[DONE 2026-03-13 (4th round)]** Ph3: **GDPR compliance review**; performance
  benchmarks defined at Ph2 gate; when `guidelines.md` conflicts with constitution,
  developer is informed and selects the resolution. Updated §12.

### Issue Tracker (Q13.1)
- [x] **[DONE 2026-03-13 (4th round)]** Local project file `docs/deviations.md` is
  the deviation log. No external issue tracker required. Updated §13.

## 5th Round — New Deferred Items (2026-03-13)

### Cascade Depth Limit Default Value (Q5.5)
- [x] The cascade depth limit is enforced (documented in §5.1), and the default
  value is **5**. Confirmed in §5.1; set as `cascade_depth_limit = 5` in
  `DEFAULTS` dict (`src/config/defaults.py`). Maximum allowed value = 100 per
  CONSTITUTION. Resolved in M5.

### VNC Implementation Stack (Q7.1)
- [ ] The specific VNC implementation inside the container (e.g., TigerVNC, x11vnc,
  Xvfb+x11vnc) is a deferred implementation-time decision. Decide at Ph1.

### Admin vs Dev Account Permissions (Q8.3)
- [ ] The specific permission set distinguishing admin from dev accounts is deferred.
  Define before the Ph2 gate. Update §8.3 and `scripts/init.py`.

### MFA / Token Authentication Implementation (Q10.1)
- [ ] A second auth factor (email or app-generated token) is required (§10), but the
  specific MFA/token mechanism has not been selected. Decide before Ph3 gate.

### Technology Stack Table — Latest vs Pinned (Q4.1)
- [ ] The §4 Technology Stack table lists "latest stable" for several packages.
  This is a documentation shorthand; actual pinned versions are in `requirements.txt`.
  Clarify whether the table should track pinned versions explicitly. Resolve with
  the dependency pinning session (HIGH PRIORITY).

### docs/error_codes.md Registry (Q6.3)
- [ ] **[NEW REQUIREMENT]** A `docs/error_codes.md` registry for all `ERR-NNNN` codes
  is now required (documented in §6.5). Create it before the first `ERR-NNNN` code
  is assigned in code.

---

## 5th Round — Resolved (2026-03-13)

- [x] **QH1**: `Last Updated` updated on every constitution change, not only on version
  bumps. Updated header note.
- [x] **Q1.1**: Multi-instance clarified — multiple instances may run, each editing a
  different workbook; one workbook may only be open for editing in one instance at a
  time. Updated §1.
- [x] **Q1.2**: **Shift+Tab** (reverse traversal) added to committed keyboard navigation.
  Updated §1.
- [x] **Q2.1**: Template `.xlsx` and `_rules.py` must always be updated and installed
  together (inseparable package rule). Updated §2.1.
- [x] **Q2.2**: Template may be replaced while app is running, provided no workbooks
  are open in any instance. Updated §2.1.
- [x] **Q2.3**: Consolidate to single output folder: `rejected_files_reports/` only.
  Removed `mismatch_reports/`. Updated §2.2b.
- [x] **Q4.2**: `# pylint: disable` must include an inline justification comment,
  identical rule to `# noqa` and `# type: ignore`. Updated §6.3.
- [x] **Q5.1**: Option A implemented — minimal username prompt at startup. Updated §5
  auth tree entry.
- [x] **Q5.2**: `src/config/` holds application-level config management code
  (reader/writer classes); top-level `config/` holds runtime data files (Docker volume
  mount). Clarified in §5 tree.
- [x] **Q5.3**: `src/exceptions/` holds all application-specific exception classes.
  Clarified in §5 tree.
- [x] **Q5.4**: Mask engine fires **only on UI-committed cell edits**. Programmatic
  changes do not trigger it. Documented in §5.1.
- [x] **Q5.5**: Cascade depth limit exists (default deferred); hard error if exceeded.
  Documented in §5.1. Default value remains open (see deferred items above).
- [x] **Q5.6**: Redo stack shares same depth cap as undo stack. Shown in settings UI
  and documented in user help. Updated §9.
- [x] **Q6.1**: Git tags on `master` must include the full pre-release suffix
  (e.g., `v0.1.0-alpha.1`). Updated §6.2.
- [x] **Q6.2**: Top-level crash handler in `main.py` is **explicitly exempt** from
  log+re-raise rule. Behaviour: structured log + crash dialog + clean exit. Updated §6.5.
- [x] **Q6.3**: `docs/error_codes.md` registry is required. All `ERR-NNNN` codes must
  be registered there. Updated §6.5. New deferred item created to initialise the file.
- [x] **Q6.4**: `.lock` file contains a **written timestamp** (ISO 8601, app-created).
  Stale-lock detection uses this timestamp, not OS file mtime. Updated §6.6.
- [x] **Q7.1**: VNC stack is a **deferred implementation-time decision**. Updated §7.1.
- [x] **Q8.1**: Developer-mode config change is the **sole permitted mechanism** for
  changing the ±0.01 tolerance. Template `_rules.py` files may not override it. Updated §8.2.
- [x] **Q8.2**: Session counter persisted in `user.config.json` as
  `"journal_session_count"`. Deleting `user.config.json` resets the counter. Updated §8.3.
- [x] **Q8.3**: Admin vs dev account permissions deferred (see deferred items). §8.3 note added.
- [x] **Q9.1**: Performance warning fires **each time** a new edit pushes undo stack past
  50 entries (runtime depth, not configured setting). Updated §9.
- [x] **Q9.2**: Username prompt is **embedded within the startup checklist screen**, not
  a separate modal. Updated §9 step 6.
- [x] **Q9.3**: Startup screen design is **intentionally left to the developer**. Must
  not replicate Tkinter ASCII-box; otherwise unconstrained. Updated §9.
- [x] **Q10.1**: Argon2id + second factor required (email or token). Bare username alone
  is not sufficient. MFA/token mechanism deferred (see deferred items). Updated §10.
- [x] **Q11.1**: Pre-release counter does **not** reset when MINOR or PATCH increments
  during a pre-release phase. Example: `0.1.0-alpha.2` + feature → `0.2.0-alpha.2`.
  Updated §11.
- [x] **Q11.2**: Bug fix during pre-release increments **PATCH**, not the alpha counter.
  Example: `0.1.0-alpha.2` + bug fix → `0.1.1-alpha.2`. Updated §11.
- [x] **Q11.3**: Checksum re-baseline requires **user confirmation prompt** (not silent).
  Updated §11. (Also updates the stale 4th-round Q11.4 entry above.)
- [x] **Q11.4**: `_metadata` sheet is `xlSheetHidden` during dev phases (developer can
  inspect), `xlSheetVeryHidden` during release phases. Updated §11.
- [x] **Q12.1**: Ph1 gate docstring requirement updated to **entire codebase** (public
  and private), not public API only. Updated §12 and the 4th-round entry above.
- [x] **Q13.1**: Minimum fields for `docs/deviations.md` entries defined: date discovered,
  section reference, description, rationale, resolution status. Updated §13.

### Architecture Decision Records (Q13.1)
- [x] **[DONE 2026-03-13]** A **commit message rationale is sufficient**. No ADR documents
  required. No `docs/adr/` folder needed. Updated §13 of the Constitution.

### Deviation Elevation Threshold (Q13.2)
- [x] **[DONE 2026-03-13]** Decision made **unilaterally by the project author with
  input from the AI pair programmer**. No minimum occurrence threshold required.
  Updated §13 of the Constitution.

### Internal Contradiction Resolution (Q13.3)
- [x] **[DONE 2026-03-13]** Resolved via thorough **AI pair-programmer review session**
  covering all affected sections before the contradiction is written into code.
  Updated §13 of the Constitution.

---

## Ph1 Deliverables — Pending Creation (Identified 2026-03-23)

The following items are explicitly mandated as Ph1 deliverables by `docs/CONSTITUTION.md`
but do not yet exist. Each must be created before the Ph1 gate.

### Default Template Specification (§2.1) — Ph1 Gate Blocker
- [ ] Create `docs/default_template_spec.md` — the living specification document
  describing the default template structure, sheet names, column layout, and data
  types. §2.1 mandates this file must exist before the Ph1 gate. A minimal version
  of the spec must exist; it is not acceptable to defer the initial version to Ph2.
  *(Cross-reference: `docs/deviations.md` — **DEV-015**)*

### Partner / Work-Package JSON Schema (§2.3) — Ph1 Gate Blocker
- [ ] Create `docs/specs/partner_wp_schema.json` — the normative JSON Schema for the
  partner/work-package data structure used by the partner field validator and any
  API or import layer. §2.3 explicitly states this file does not yet exist and is a
  required Ph1 deliverable; it must be created and populated before the Ph1 gate.
  *(Cross-reference: `docs/deviations.md` — **DEV-015**)*

### HealEvent Class and `src/core/heal.py` (§8.4) — Ph1 Deliverable
- [ ] Create `src/core/heal.py` defining the `HealEvent` class used by the startup
  integrity and heal sequence (§8.4). §8.4 explicitly mandates this as a Ph1
  deliverable. This is also tracked as part of the larger `src/core/` structural
  gap — see "Architecture Gaps — Identified 2026-03-23" below.
  *(Cross-reference: `docs/deviations.md` — **DEV-015**, **DEV-009**)*

### `requirements-build.txt` (§14.2) — Ph1 Deliverable
- [ ] Create `requirements-build.txt` to pin desktop packaging tool versions
  (PyInstaller 6.14.1, Briefcase 0.3.23). §14.2 mandates this file be created
  "immediately on first need" and must exist before the Ph1 gate. Until it is
  created, desktop packaging tool versions are effectively untracked and enforcement
  is a developer-honor rule only. No automated CI check exists until this file and
  CI are updated.
  *(Cross-reference: `docs/deviations.md` — **DEV-015**)*

### Greeting Screen Welcome / Welcome Back Step Sequences (§9) — Ph1 Deliverable
- [x] Define and document the exact step sequences for both the Welcome (first-time
  user) and Welcome Back (returning user) greeting screen variants. §9 mandates
  these must be specified and documented before the Ph1 gate. The step count (M)
  is not hardcoded in the constitution; the developer determines the sequence at
  implementation time and documents it before the Ph1 gate. M must reflect the
  greeting screen's own step count, not the startup checklist step count.

  **Resolved M9.13 (feature/startup-sequence):**
  Implemented in `src/gui/greeting_screen.py` — `GreetingScreenDialog(QDialog)`.
  M = 3 for both variants.  The three steps are **independent of** the 8-step
  startup checklist.

  - **Welcome (first-time user) — M = 3:**
    1. Preparing your workspace…
    2. Creating required directories…
    3. Ready — click OK to continue.

  - **Welcome Back (returning user) — M = 3:**
    1. Loading your preferences…
    2. Checking recent activity…
    3. Ready — click OK to continue.

  Variant selection: controlled by `onboarding_complete` (bool) in
  `user_<username>.config.json`.  When `onboarding_complete` is absent or `false`,
  the Welcome variant is shown and `onboarding_complete` is written `true` after
  the first successful login.  The Welcome Back dialog can be suppressed by setting
  `show_welcome_back: false` in the per-user config.

### Definitive Help Menu Content (§9.1) — Required Before Alpha Release
- [x] Replace the temporary placeholder Help text (Title: "Hub", Subheading:
  "Attention needed", Body: "Help menu"). §9.1 mandates this must be replaced before
  the Alpha release; placeholders are not permitted in Alpha or later. The
  Help window must be an independent non-modal top-level pop-up window — not embedded
  in the main window, not modal. Definitive content is deferred; location and format
  TBD at implementation time.

  **Resolved M9.14 (feature/startup-sequence):**
  Implemented in `src/gui/help_window.py` — `HelpWindow(QWidget)` with
  `Qt.WindowType.Window` (non-modal, independent top-level).  Singleton helper
  `show_help_window(parent)` re-raises existing window if already open.
  Help menu action is wired in `src/gui/main_window.py` (`_on_show_help`).
  Definitive HTML content covers: Getting Started, Opening a Workbook,
  Adding Partners, Work Packages, Budget Overview, Preferences,
  Keyboard Shortcuts, Support.

---

## Architecture Gaps — Identified 2026-03-23

The following structural gaps were discovered during the 2026-03-23 architecture audit.
Each represents a mismatch between the current codebase and the §5 architecture tree.
Corresponding deviation entries are logged in `docs/deviations.md`. Resolution of each
item requires creating the missing canonical structure and migrating or removing
non-canonical files.

### `src/exceptions/exceptions.py` and §6.5 Hierarchy (§5, §6.5) — Ph1 Gate Blocker
- [ ] Create `src/exceptions/exceptions.py` containing all 9 mandatory §6.5 exception
  classes: `ProjectBudgetinatorError` (base), `TemplateError`, `WorkbookError`,
  `LockError` (child of `WorkbookError`), `MaskEngineError`, `ValidationError`,
  `ConfigError`, `SecurityError`, `IntegrityError`, `BackupError`. Update
  `src/exceptions/__init__.py` to re-export only these classes via the canonical short
  form (e.g., `from src.exceptions import WorkbookError`). Migrate all call sites away
  from `budget_exceptions.py` and `database_exceptions.py`; phase out those modules.
  *(Cross-reference: `docs/deviations.md` — **DEV-005**)*

### `src/config/` Canonical Modules (§5) — Ph1 Deliverables
- [ ] Create the three mandated `src/config/` modules (all Ph1 deliverables):
  - `config_reader.py` — reads and deserialises config JSON files
  - `config_writer.py` — writes config changes atomically
  - `defaults.py` — default values for all config keys; source of truth for first-run defaults

  Resolve the 6 non-canonical modules currently in `src/config/`
  (`config_integration.py`, `dynamic_config.py`, `workpackage_table_format.py`,
  `partner_table_format.py`, `fix_format.py`, `excel_mappings.py`): each must be
  either incorporated into the canonical structure, retained under a constitution
  amendment, or removed with call sites updated.
  *(Cross-reference: `docs/deviations.md` — **DEV-008**)*

### `src/core/` Canonical Modules (§5, §8.4) — Ph1 Deliverables
- [ ] Create the four mandated `src/core/` canonical modules (Ph1 deliverables):
  - `template.py` — template schema definition & validation
  - `workbook.py` — open/save/import xlsx; sole owner of in-memory state
  - `mask_engine.py` — cross-table propagation rules; writes Excel formulas on save
  - `error.py` — QApplication.notify override; sys.excepthook; crash dialog (§6.5)

  Also create `heal.py` (see Ph1 Deliverables section above).
  Resolve the 5 non-canonical modules (`diagnostics.py`, `excel_service.py`,
  `initialize.py`, `preferences.py`, `project.py`): migrate, incorporate, or remove.
  *(Cross-reference: `docs/deviations.md` — **DEV-009**)*

### `src/auth/` Extra Modules (§5) — Requires Architecture Decision
- [ ] `src/auth/` contains 5 modules not in the §5 architecture tree:
  `auth_manager.py`, `password_utils.py`, `profile_manager.py`, `session_manager.py`,
  `user_manager.py`. The §5 tree specifies only `auth/__init__.py`. These modules
  must either be consolidated into `__init__.py`, retained under a formal constitution
  amendment, or removed with all call sites updated. Resolve before the Ph1 gate.
  *(Cross-reference: `docs/deviations.md` — **DEV-010**)*

### `src/services/` Canonical Module and Non-Canonical Files (§5)
- [ ] `backup_service.py` is the sole canonical module in `src/services/` per §5; it
  does not yet exist. Four non-canonical modules are present (`excel_service.py`,
  `partner_service.py`, `service_container.py`, `workpackage_service.py`). Create
  `backup_service.py` and resolve each non-canonical module (migrate, incorporate, or
  remove). Note: §5 explicitly prohibits `export_service.py` and `reporting_service.py`
  from existing until their implementing phase.
  *(Cross-reference: `docs/deviations.md` — **DEV-011**)*

### `src/db/` Placeholder Stubs (§5) — Ph1 Deliverables
- [ ] Create `src/db/` (not `src/database/`) with four Ph1 placeholder stub files:
  - `__init__.py` — empty placeholder
  - `connection.py` — every public method raises `NotImplementedError` (MySQL Ph2)
  - `schema.py` — every public method raises `NotImplementedError` (MySQL Ph2)
  - `audit_repository.py` — every public method raises `NotImplementedError` (MySQL Ph2)

  Rename `src/database/` to `src/db/` and restructure accordingly. Resolve
  `db_manager.py` and `models.py` (migrate or remove with call sites updated).
  *(Cross-reference: `docs/deviations.md` — **DEV-012**)*

### `src/gui/` Canonical PyQt6 Modules (§5, §9) — Ph1 Deliverables
- [ ] Create the three mandated `src/gui/` canonical modules:
  - `main_window.py` — main application window (PyQt6; conditional `devtools` import)
  - `template_editor.py` — template creation/editing view (PyQt6)
  - `table_view.py` — editable data table widget (PyQt6)

  Non-canonical `src/gui/` files are primarily Tkinter-era modules covered by the
  Tkinter → PyQt6 migration (DEV-001); they must be removed as part of that migration.
  *(Cross-reference: `docs/deviations.md` — **DEV-013**)*

### `src/validation/` Directory Structure (§5)
- [ ] Restructure `src/validation.py` (single flat file) into the §5-mandated
  `src/validation/` package directory containing:
  - `schema_validator.py` — template conformance checks
  - `input_validator.py` — field-level plausibility checks
  - `rules.py` — business validation rules (configurable)

  All call sites importing from `src.validation` must be updated.
  *(Cross-reference: `docs/deviations.md` — **DEV-014**)*

---

## Deferred Decisions — Newly Tracked (2026-03-23)

The following items are referenced in `docs/CONSTITUTION.md` as tracked in
`docs/OPEN_ITEMS.md` but were not yet present in this file. Added 2026-03-23.

### Template Sentinel TTL and Polling Interval (§2.1)
- [ ] The template sentinel TTL (time-to-live) and polling interval are both OPEN_ITEMS
  per §2.1. Neither value is hardcoded — both are governance metadata to be set when
  this OPEN_ITEM is resolved. The TTL must be explicitly set at the moment of resolution
  and must not be left undefined in the resolved OPEN_ITEMS entry.

### Heartbeat Mechanism for Instance Registration Liveness (§1, §6.6)
- [ ] The exact heartbeat mechanism for instance registration liveness (to detect that a
  registered instance is still alive) is an OPEN_ITEM per §1/§6.6. This is not a Ph1
  gate criterion; it may remain open at the Ph1 gate provided it is tracked here.
  Define the mechanism before it is implemented.

### `registered_email` In-App Admin Flow (§10)
- [ ] §10 mandates that changing a `registered_email` is achievable via a dedicated
  in-app admin flow in addition to `scripts/init.py`. The UI location is TBD;
  the flow design is deferred. Resolve at implementation time; update §10 with
  the finalised UI location when implemented.

### MySQL Driver Selection (§4) — Ph2 Decision
- [x] **[DECIDED 2026-03-26 — M-Ph2-0]** Selected driver: **`PyMySQL`** (MIT licence).
  Rationale documented in `docs/mysql_transition_strategy.md §2`. `mysqlclient`
  eliminated (C extension; incompatible with `python:3.12-slim` clean build).
  `mysql-connector-python` eliminated (GPL licence risk relative to MIT alternative;
  historical API brittleness). `PyMySQL` 1.1.x: pure Python, MIT, Python 3.12 wheel
  confirmed, MySQL 8.4.x compatible.
  **Constitutional update sequence**: §4 table must be updated before `PyMySQL` is
  added to `requirements.txt` (M-Ph2-4.1 prerequisite — not yet done).

### MySQL — Ph2 Open Items (raised by M-Ph2-0, `docs/mysql_transition_strategy.md §6`)

#### OI-Ph2-MySQL-01 — `caching_sha2_password` Plugin Compatibility with PyMySQL
- [ ] MySQL 8.4.3 defaults to `caching_sha2_password` for new accounts. PyMySQL 1.1.x
  supports this plugin but may require SSL or an explicit `auth_plugin` parameter.
  Verify the exact configuration during M-Ph2-4.1 connection testing. If SSL is
  required in the dev environment, document the setting in `docker-compose.yml` and
  `.env.example`. **Phase**: Ph2 / M-Ph2-4.1. **Blocker**: Yes — must resolve before
  `src/db/connection.py` can connect to the `db` service.

#### OI-Ph2-MySQL-02 — PyMySQL Exact Version Pin
- [ ] Confirm the latest stable `PyMySQL` release with MySQL 8.4.3 compatibility and
  pin the exact version (e.g., `PyMySQL==1.1.1`) in `requirements.txt` during M-Ph2-4.1.
  **Phase**: Ph2 / M-Ph2-4.1. **Blocker**: Yes — blocks `requirements.txt` update.

#### OI-Ph2-MySQL-03 — Development Seed SQL Script Assessment
- [ ] Assess whether a seed SQL script (bind-mounted to `/docker-entrypoint-initdb.d/`
  in `docker-compose.dev.yml`) is needed to pre-populate `workbooks` records for
  development and integration testing. Decide during M-Ph2-4.4. **Phase**: Ph2 /
  M-Ph2-4.4. **Blocker**: No — optional development aid.

#### OI-Ph2-Cred-01 — `.gitignore` Missing Bare `.env` Entry
- [ ] The current `.gitignore` contains `.env/` (directory) and `.env.local` but NOT
  a bare `.env` file entry. The credentials file for development is `.env` (not a
  directory). This gap must be closed in M-Ph2-4.4 **before** any `.env` file is
  created on the developer machine. Failure to close this gap is a security gate
  blocker. **Phase**: Ph2 / M-Ph2-4.4. **Blocker**: Yes — security; blocks `.env`
  file creation on feature branch.

#### OI-Ph2-Cred-02 — Docker Secrets Production Configuration
- [ ] The exact Docker secrets configuration for production credential injection has
  not been designed. `src/db/connection.py` must have a production path that reads
  credentials from Docker secret files (not environment variables). Design and
  implement during M-Ph2-4.4. **Phase**: Ph2 / M-Ph2-4.4. **Blocker**: No —
  acceptable to resolve at Ph2 gate review; dev environment uses `.env`.

### Performance Benchmarks (§12) — Mandatory Ph2 Gate Criterion
- [ ] Startup time, file-open latency, and maximum tested file size benchmarks have not
  been defined. §12 mandates these benchmarks be defined and committed to
  `docs/OPEN_ITEMS.md` before the Ph2 gate. **Ph3 cannot proceed without defined
  benchmarks.** This entry is a placeholder; the actual numeric targets must be
  populated before the Ph2 gate.

### GDPR Checklist Document (§12) — Ph3 Deliverable
- [ ] A project-maintained GDPR checklist document is required before the Ph3 gate.
  §12 mandates this document be authored and committed by the Ph3 gate (not earlier —
  it is not a Ph1 or Ph2 deliverable). No external audit is required; an internal review
  against this checklist is sufficient. The checklist document has not been created;
  its location and format are deferred.

### Full Colour Scheme / Font Customisation (§9) — Post-Beta
- [ ] Full user-selectable colour schemes and font customisation are deferred to post-beta.
  §9 confirms this as a named future preference item. **Note**: the built-in light and
  dark themes are NOT deferred — they are active from alpha onward through all release
  phases. Only the additional custom colour/font layer is deferred here.

### Ph2 Sub-Phase Breakdown (§12) — ✅ DEFINED 2026-03-25

- [x] **[DEFINED 2026-03-25]** Ph2 sub-phase breakdown committed to `docs/OPEN_ITEMS.md`
  per §12 mandate (after Ph1 gate tag, before first Ph2 feature commit). Detailed task
  list: `docs/TASKS_PH2.md`. Target version: `v0.1.0-beta.1`.

**Critical path**: `M-Ph2-0` → `{M-Ph2-1, M-Ph2-2, M-Ph2-4, M-Ph2-5, M-Ph2-7}` →
`M-Ph2-3` *(after M-Ph2-2)* + `M-Ph2-6` *(after M-Ph2-4)* → `M-Ph2-8`

| Sub-phase | Feature branch | Primary deliverable | Gate blocker? | Status |
|-----------|----------------|---------------------|---------------|--------|
| **M-Ph2-0** | `feature/ph2-foundation` | `docs/mysql_transition_strategy.md` — JSON→MySQL coexistence strategy. **Must be the first commit of Ph2; no sub-phase work begins before this exists.** | Yes | 🔴 OPEN |
| **M-Ph2-1** | `feature/schema-strict-enforcement` | Schema-strict file rejection (hard block, no fallback/best-effort opens); mismatch report export to JSON (§2.2b) | Yes | 🔴 OPEN |
| **M-Ph2-2** | `feature/mask-engine-activation` | Ph1 passthrough stub activated into full mask rule enforcement; all mask rules covered by tests | Yes | 🔴 OPEN |
| **M-Ph2-3** | `feature/plausibility-rules` | Lightweight single-cell/single-row plausibility checks (§8.2); hard-block and soft-warning tiers active. *Depends on M-Ph2-2.* | Yes | 🔴 OPEN |
| **M-Ph2-4** | `feature/mysql-introduction` | MySQL 8.4.3 Docker service; Python driver selected (§4 Constitution update required first); `src/db/` fully implemented; every file open/save/close recorded; schema migrations committed | Yes | 🔴 OPEN |
| **M-Ph2-5** | `feature/auth-completion` | Full Argon2id implementation; admin vs dev permissions model defined (§10); `registered_email` in-app admin flow resolved (FN-6) | Yes | 🔴 OPEN |
| **M-Ph2-6** | `feature/stale-lock-detection` | Heartbeat mechanism for instance liveness (FN-5); stale-lock detection and healing active (DEV-004 resolved); startup step 5 un-skipped. *Depends on M-Ph2-4.* | Yes | 🔴 OPEN |
| **M-Ph2-7** | `feature/test-docstrings-coverage` | Google-style docstrings on all test modules and test functions (§6.4); coverage ≥ 80% sweep. *Can run in parallel with any sub-phase.* | Yes | 🔴 OPEN |
| **M-Ph2-8** | `feature/ph2-gate` | Performance benchmarks defined and committed; Dockerfile build checksum (Q7.4); Trivy CVE scan configured; `bumpver update` to `v0.1.0-beta.1`; Ph2 gate verification | Yes | 🔴 OPEN |

**Ph2 gate criteria** (§12 — all must be met before `v0.1.0-beta.1` is tagged on `master`):
- [ ] `docs/mysql_transition_strategy.md` committed as first Ph2 commit (M-Ph2-0)
- [ ] All mask rules exercised by tests (M-Ph2-2)
- [ ] Schema-strict rejection active; mismatch report export tested (M-Ph2-1)
- [ ] Plausibility rules active; hard-block and soft-warning tiers tested (M-Ph2-3)
- [ ] MySQL schema migrated and tested; every file open/save/close recorded (M-Ph2-4)
- [ ] Full Argon2id auth active; admin/dev permissions model defined (M-Ph2-5)
- [ ] Full stale-lock detection and healing active; startup step 5 un-skipped (M-Ph2-6)
- [ ] Google-style docstrings on test modules and test functions (M-Ph2-7)
- [ ] Coverage ≥ 80% (entire codebase) (M-Ph2-7)
- [ ] Performance benchmarks (startup time, file-open latency, max tested file size) defined and committed here (M-Ph2-8 — **mandatory**; Ph3 cannot proceed without)
- [ ] Dockerfile build checksum implemented (M-Ph2-8 / Q7.4)
- [ ] Trivy CVE scan configured; 0 CRITICAL/HIGH CVEs (M-Ph2-8 / FN-7)

---

## Ph0 Gate Items — Resolved (2026-03-24)

All items below were resolved during the Ph0 implementation pass on 2026-03-24.
Corresponding `docs/deviations.md` entries (DEV-016 through DEV-020) have been marked `resolved`.

### Docker Baseline — Ph0 Gate Blocker (G-0-3) ← **RESOLVED**
- [x] Create `Dockerfile` — base image `python:3.8-slim` (EOL; Python 3.12 migration is
  Ph1 HIGH PRIORITY), non-root user `appuser` (UID/GID configurable at runtime via
  `docker-compose.yml` `user:` field — see §7.1), six named volumes
  (`/app/workbooks`, `/app/config`, `/app/logs`, `/app/backups`, `/app/templates`,
  `/app/runtime`). VNC integration point must have a clearly labelled placeholder
  comment block (§7.1). Build-time checksum validation is a Ph1 deliverable (§7.2,
  OPEN_ITEMS "Dockerfile Build Checksum Implementation Q7.4") — include a placeholder
  `ARG SRC_ARCHIVE_SHA256` and a commented-out validation `RUN` block.
- [x] Create `docker-compose.yml` — `user: "1000:1000"` default, all six volumes mapped,
  `ENABLE_STALE_LOCK_CHECK` environment variable defined (initially set to `false`
  per DEV-004 / §6.6), `PB_DEV_MODE` environment variable defined (set to `1` during
  Ph1 development per §7.3 developer workaround). Note: obsolete `version: "3.9"`
  attribute was intentionally omitted (Compose V2 ≥2.17 warning; not in spec).
- [x] Create `.dockerignore` — exclude `.git/`, `__pycache__/`, `*.pyc`, `*.pyo`,
  `tests/`, `docs/`, `.venv/`, `*.egg-info`, `dist/`, `build/`.
- [x] Container confirmed to build successfully (`projectbudgetinator-1-app`; Python 3.8.20;
  non-root `appuser`). Note: `docker compose up` exits code 1 at runtime due to
  `libtk8.6.so` missing from `python:3.8-slim` — a known consequence of DEV-001
  (Tkinter codebase). Build artefacts and container creation pass G-0-3; full
  application runtime requires Ph1 Tkinter→PyQt6 migration.
  *(Cross-reference: `docs/deviations.md` — **DEV-016**)*

### Version String Correction — Ph0 Scope Item ← **RESOLVED**
- [x] Correct `src/version.py`:
  - `__version__ = "0.1.0-alpha.1"` (was `"1.0.0"`)
  - `__schema__ = 1` (integer — was `"v1"` string; §11 states schema version is a
    monotonic integer, not a SemVer string)
- [x] Correct `pyproject.toml` version field: `version = "0.1.0-alpha.1"` (was `"0.1.0"`).
  *(Cross-reference: `docs/deviations.md` — **DEV-017**, **DEV-019**)*

### `pyproject.toml` bumpver Configuration — Ph0 Scope Item ← **RESOLVED**
- [x] Added `[tool.bumpver]` section to `pyproject.toml`. Minimum required fields:
  `current_version`, `version_pattern`, `commit = true`, `tag = true`, `push = false`.
  Files to update on bump: `src/version.py::__version__` and `pyproject.toml::version`.
  This was recorded as "[DONE 2026-03-13]" in the Version Sync Tooling (Q11.1) entry
  above but the configuration block was never actually added — this item supersedes
  that "done" claim for the `pyproject.toml` configuration step only.
  *(Cross-reference: `docs/deviations.md` — **DEV-019**)*

### Pylint Docstring Rules — Ph0 Binding Violation Fix ← **RESOLVED**
- [x] Removed `C0114`, `C0115`, `C0116` from the `disable` list in `[tool.pylint]` in
  `pyproject.toml` and also from `.pylintrc`. §6.4 mandates Google-style docstrings
  on all callables and these rules enforce that mandate. Existing docstring gaps are
  expected and will be addressed during Ph1 as part of the codebase-wide docstring
  milestone.
  *(Cross-reference: `docs/deviations.md` — **DEV-020**)*

### `requirements-dev.txt` — Ph0→Ph1 Boundary Item ← **RESOLVED**
- [x] Created `requirements-dev.txt` with minimum-version pins for all §4 dev tools.
  Note: exact `pip freeze` pins could not be captured because dev tools are not
  installed in the active Python 3.12 environment; minimum versions were used.
  Exact pins must be updated after `pip install -r requirements-dev.txt` is run
  (see Fleeting Note FN-4 in `docs/TASKS_PH0.md`).
  **[UPDATED 2026-03-24 via FN-4]** Exact `==` pins regenerated from `pip freeze`:
  `pytest==9.0.2`, `pytest-cov==7.1.0`, `pytest-mock==3.15.1`, `coverage==7.13.5`,
  `mypy==1.19.1`, `pylint==4.0.5`, `flake8==7.3.0`, `bandit==1.9.4`,
  `black==26.3.1`, `isort==8.0.1`, `bumpver==2025.1131`.
  *(Cross-reference: `docs/deviations.md` — **DEV-018**)*

---

*Last updated: 2026-03-24 (Ph1 now active; Ph0 gate complete, all Ph0 gate items resolved; FN-4 exact pins applied to `requirements-dev.txt`; DEV-021 added to `docs/deviations.md`)*
