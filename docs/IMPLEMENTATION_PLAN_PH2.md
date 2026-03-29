# ProjectBudgetinator — Phase 2 Implementation Plan

**Target version**: `v0.1.0-beta.1`  
**Target branch**: `develop` (feature branches merged per §6.1 and §6.8)  
**Gate tag**: `v0.1.0-beta.1` (applied to `master` after all milestones pass)  
**Reference documents**:
- `docs/CONSTITUTION.md` — authoritative specification (§ references throughout)
- `docs/deviations.md` — active deviation log (DEV-NNN references throughout)
- `docs/OPEN_ITEMS.md` — deferred decisions and pending deliverables (section names cited)
- `docs/TASKS_PH2.md` — actionable task checklist derived from this plan (mark `[x]` there)
- `docs/mysql_transition_strategy.md` — Ph2 first commit; architectural coexistence model

**Plan status**: ACTIVE — Ph2 in progress (activated 2026-03-25 after `v0.1.0-alpha.2` gate on `master`)

---

## 1. Ph2 Gate Criteria (§12)

The following conditions must **all** pass before the gate tag `v0.1.0-beta.1` is applied.
Reproduced verbatim from §12 as the acceptance criteria for M-Ph2-8.

| # | Gate criterion | Source |
|---|---|---|
| G-1 | All Ph2 objectives complete (see §2 Milestone Summary) | §12 |
| G-2 | `python run_static_analysis.py` exits clean: zero mypy strict errors; zero flake8 errors; bandit zero HIGH; pylint ≥ 9.0/10; bandit zero MEDIUM | §6.3, §12 |
| G-3 | `docker compose up` runs the application without error (MySQL service healthy; app `depends_on` MySQL with `condition: service_healthy`) | §7.1, §12 |
| G-4 | 80% branch coverage across the **entire codebase** (`pytest --cov=src --cov-branch`) | §6.2, §12 |
| G-5 | All mask rules exercised by tests; `src/core/mask_engine.py` individually reaches ≥ 80% branch coverage | §12 |
| G-6 | Mismatch report export tested; schema-strict rejection raises `WorkbookError`; no fallback path | §2.2b, §12 |
| G-7 | MySQL schema created, migrated, and tested; file open/save/close each produce a `file_events` record; integration tests pass | §12 |
| G-8 | Full Argon2id password verification active; account lockout after 5 consecutive failures; TOTP verified when `mfa_secret` non-null; admin/dev/user permission matrix documented and enforced | §10, §12 |
| G-9 | Stale-lock detection and healing active; startup checklist step 5 executes (not INTENTIONALLY SKIPPED) when `ENABLE_STALE_LOCK_CHECK=true`; DEV-004 resolved | §6.6, §9, §12 |
| G-10 | Google-style docstrings on **test modules and test functions** (previously exempted at Ph1) | §6.4, §12 |
| G-11 | Performance benchmarks (startup time, file-open latency, maximum tested file size) defined and committed to `docs/OPEN_ITEMS.md` under "Performance Benchmarks — Defined at Ph2 Gate" | §12 |
| G-12 | Dockerfile build checksum validation active (Q7.4 — deferred from Ph1) | §7.2, §12 |
| G-13 | Trivy CVE scan: zero CRITICAL/HIGH findings; baseline scan result documented in `docs/OPEN_ITEMS.md` | §14, §12 |
| G-14 | `docs/mysql_transition_strategy.md` is the **first new-file commit** on `develop` after the Ph1 gate tag `v0.1.0-alpha.2` | §12 |

No inline suppression (`# noqa`, `# type: ignore`, `# pylint: disable`) may appear
without an accompanying inline comment explaining why. This rule is binding from Ph0 (§6.3).

---

## 2. Milestone Summary and Critical Path

| ID | Milestone | Blocks | Key CONSTITUTION refs | DEV/FN refs | OPEN_ITEMS section |
|----|---|---|---|---|---|
| **M-Ph2-0** | Ph2 Foundation — JSON→MySQL strategy document | All other Ph2 milestones | §12 | — | Ph2 Sub-Phase Breakdown (§12 mandate); JSON→MySQL Transition Strategy |
| **M-Ph2-1** | Schema-strict enforcement + mismatch report export | M-Ph2-8 (gate criterion G-6) | §2.2b, §5, §12 | DEV-015 (partial) | Schema-strict file rejection; Mismatch report export |
| **M-Ph2-2** | Mask engine activation | M-Ph2-3, M-Ph2-8 (gate criterion G-5) | §5.1, §12 | — | Mask engine (activating Ph1 stub) |
| **M-Ph2-3** | Plausibility rules (single-cell / single-row) | M-Ph2-8 | §8.2, §12 | — | Plausibility rules scope |
| **M-Ph2-4** | MySQL 8.4.3 introduction + `src/db/` full implementation | M-Ph2-6, M-Ph2-8 (gate criterion G-7) | §4, §5, §12 | DEV-012; FN-Ph2-1, FN-Ph2-2 | Python MySQL Driver Selection; Docker MySQL service |
| **M-Ph2-5** | Auth completion — Argon2id + permissions | M-Ph2-8 (gate criterion G-8) | §10, §12 | FN-Ph2-5 (FN-6) | Auth & User Identification (Q5.4); Admin/Dev permissions |
| **M-Ph2-6** | Stale-lock detection and healing | M-Ph2-8 (gate criterion G-9) | §6.6, §8.4, §9, §12 | DEV-004; FN-Ph2-4 (FN-5) | Stale-lock detection (DEV-004); Heartbeat mechanism |
| **M-Ph2-7** | Test docstrings + coverage sweep | M-Ph2-8 (gate criteria G-4, G-10) | §6.2, §6.4, §12 | — | Coverage; Test module docstrings |
| **M-Ph2-8** | Gate verification — benchmarks, Trivy, version bump, tag | — | §11, §12 | FN-Ph2-3 (FN-7) | Performance Benchmarks; CVE Scan Baseline; Ph2 gate criteria |

**Critical path**:
```
M-Ph2-0 → {M-Ph2-1, M-Ph2-2, M-Ph2-4, M-Ph2-5, M-Ph2-7}
         → M-Ph2-3 (after M-Ph2-2) + M-Ph2-6 (after M-Ph2-4)
         → M-Ph2-8
```

M-Ph2-1, M-Ph2-2, M-Ph2-4, M-Ph2-5, and M-Ph2-7 may execute in parallel after M-Ph2-0.
M-Ph2-3 depends on M-Ph2-2 (mask engine must be active; plausibility builds on top of it).
M-Ph2-6 depends on M-Ph2-4 (MySQL preferred as heartbeat persistence layer; file-based
fallback is acceptable only if MySQL is unavailable at startup).
M-Ph2-8 gates on all of M-Ph2-0 through M-Ph2-7.

---

## 3. Branch Strategy (§6.1, §6.8)

Each milestone is implemented on a dedicated feature branch (`feature/<name>`). All
feature branches merge into `develop`; no direct commits to `develop` or `master`.
Every merge into `develop` requires a self-review using the §6.7 checklist, noted
in the merge commit body (e.g., `Reviewed: §6.7 checklist passed.`).

**Merge from `develop` to `master`** at the Ph2 gate requires all four conditions per §6.1:
- (a) `python run_static_analysis.py` clean (G-2)
- (b) Branch coverage ≥ 80% (G-4)
- (c) All Ph2 gate criteria G-1 through G-14 confirmed
- (d) Merge commit tagged `v0.1.0-beta.1`

Branch names per milestone:

| Branch | Milestone |
|---|---|
| `feature/ph2-foundation` | M-Ph2-0 |
| `feature/schema-strict-enforcement` | M-Ph2-1 |
| `feature/mask-engine-activation` | M-Ph2-2 |
| `feature/plausibility-rules` | M-Ph2-3 |
| `feature/mysql-introduction` | M-Ph2-4 |
| `feature/auth-completion` | M-Ph2-5 |
| `feature/stale-lock-detection` | M-Ph2-6 |
| `feature/test-docstrings-coverage` | M-Ph2-7 |
| `feature/ph2-gate` | M-Ph2-8 |

Commit messages follow Conventional Commits 1.0.0 (§6.8).
Permitted types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `build`.

---

## 4. Technology Stack (Ph2 Reference)

Authoritative source: `docs/CONSTITUTION.md §4`. On any conflict, the Constitution governs.
This section documents Ph2-specific additions and changes to the Ph1 stack.

### 4.1 Runtime Stack — Ph2 Additions

| Layer | Technology | Ph2-specific notes |
|---|---|---|
| **Language** | **Python 3.12** | Unchanged from Ph1. |
| **GUI Framework** | **PyQt6** (pinned) | Unchanged from Ph1. Full migration completed in Ph1 M8. |
| **xlsx Read/Write** | **openpyxl** (pinned) | Unchanged from Ph1. |
| **Database** | **MySQL 8.4.3** | **New in Ph2.** Introduced in M-Ph2-4. Docker service `mysql:8.4.3`. Metadata and audit persistence — file-level events only. Cell-level events remain in JSON journals (coexistence model; see §12 and `docs/mysql_transition_strategy.md`). |
| **MySQL Driver** | **TBD — selected in M-Ph2-4.1** | Candidates: `mysql-connector-python` (Oracle; GPL/commercial), `PyMySQL` (pure Python; MIT), `mysqlclient` (C extension; LGPL). Selection criteria: Python 3.12 wheel availability, Docker `python:3.12-slim` build compatibility, license constraints (§14.4), maintenance status. The selected driver is pinned in `requirements.txt`; §4 Technology Stack table in `CONSTITUTION.md` is updated *before* the driver is added to `requirements.txt`. |
| **Password Hashing** | **argon2-cffi** (pinned) | Present in Ph1 (placeholder). **Ph2 activates full Argon2id verification** in `src/auth/__init__.py` (M-Ph2-5). `hashlib` remains prohibited for credentials. |
| **TOTP / MFA** | **pyotp** (pinned) | **New in Ph2.** Added to `requirements.txt` (M-Ph2-5.2). Used for TOTP verification when `mfa_secret` is non-null. If absent: MFA returns `True` unconditionally (Ph1 no-op behaviour). |
| **Data Model** | **pandas** (pinned) | Ph1 scope restriction unchanged: only for mismatch report generation and comparison logs. No new `pandas` use cases added in Ph2. |
| **Logging** | Python `logging` (structured JSON) | Unchanged. JSON → MySQL handoff for file-level events via `AuditRepository`. Cell-level events stay in JSON journals. |

### 4.2 Development & QA Tools — Ph2 Additions

| Tool | Ph2 gate constraint | Notes |
|---|---|---|
| **mypy** | Zero errors; `strict = True` | Unchanged from Ph1. |
| **pylint** | Score ≥ 9.0/10 | Unchanged from Ph1. |
| **flake8** | Zero errors | Unchanged from Ph1. |
| **bandit** | Zero HIGH; zero MEDIUM | Unchanged from Ph1. |
| **black** | Auto-format before gate check | Unchanged from Ph1. |
| **isort** | Import ordering before gate check | Unchanged from Ph1. |
| **pytest + pytest-cov** | **80% branch coverage** entire codebase; `mask_engine.py` individually ≥ 80% branch coverage | Same 80% target as Ph1; scope explicitly includes test-module docstrings now required (G-10). |
| **Trivy** | **Zero CRITICAL/HIGH CVEs** in the built Docker image (G-13) | **New in Ph2 (M-Ph2-8.3).** Integrated into `run_static_analysis.py`. Run as `trivy image projectbudgetinator-1-app`. Baseline documented in `docs/OPEN_ITEMS.md`. |
| **bumpver** | Ph2 gate bump: `0.1.0-alpha.2` → `0.1.0-beta.1` (M-Ph2-8.6) | Bump command: `python -m bumpver update --tag beta --tag-num 1`. |

### 4.3 Container Stack — Ph2 Changes

| Component | Version / constraint | Ph2 notes |
|---|---|---|
| **Docker Engine** | ≥ 23.0 | Unchanged from Ph1. |
| **Docker Compose V2** | ≥ 2.17 | Unchanged from Ph1. |
| **Base image** | `python:3.12-slim@sha256:<digest>` | Digest committed in M1 (Ph1); finalised/re-verified in M-Ph2-8.2 (Dockerfile checksum activation). |
| **MySQL service** | `mysql:8.4.3` | **New in Ph2 (M-Ph2-4.4).** Named volume `mysql_data:/var/lib/mysql`. Health check: `mysqladmin ping -h localhost`. Application service `depends_on` with `condition: service_healthy`. |
| **Credential management** | Environment variables (dev) / Docker secrets (production) | MySQL credentials sourced from `.env` file in development (listed in `.gitignore`); Docker secrets in production. **Never hardcoded** — gate blocker if violated (FN-Ph2-1). |
| **`ENABLE_STALE_LOCK_CHECK`** | Set to `true` (both `docker-compose.yml` and `docker-compose.dev.yml`) | **Changed from Ph1** (was `false`). Activated in M-Ph2-6.3 once stale-lock detection is implemented (G-9). |

**Required `docker-compose.yml` environment variables at Ph2** (additions over Ph1):

| Variable | Value (Ph2) | Purpose |
|---|---|---|
| `ENABLE_STALE_LOCK_CHECK` | `true` | Step 5 of the startup checklist executes the heal flow (not INTENTIONALLY SKIPPED). Set in M-Ph2-6.3. |
| `MYSQL_ROOT_PASSWORD` | From `.env` / Docker secret | MySQL root credential. Never hardcoded. |
| `MYSQL_DATABASE` | From `.env` / Docker secret | Database name for ProjectBudgetinator. |
| `MYSQL_USER` | From `.env` / Docker secret | Application database user. |
| `MYSQL_PASSWORD` | From `.env` / Docker secret | Application database password. |

### 4.4 Ph2 Code-Writing Constraints

The Ph1 constraints from §4.5 remain in force. Ph2 adds the following:

| Constraint | Applies to | Source |
|---|---|---|
| MySQL driver must be in `requirements.txt` only *after* §4 `CONSTITUTION.md` is updated | `feature/mysql-introduction` branch | §4, §12 (G-14 sequence rule) |
| MySQL credentials must never be hardcoded; only env vars or Docker secrets | `src/db/connection.py`, `docker-compose.yml`, `.env` | §10, FN-Ph2-1 |
| `.env` file must be in `.gitignore`; never committed | Repository root | §10 |
| `accounts.json` remains the auth store in Ph2; MySQL does not store credentials | `src/auth/`, `src/db/` | §10 (Argon2id PHC string stays in `accounts.json`) |
| Cell-level events remain in JSON journals; MySQL receives only file-level events | `src/db/audit_repository.py`, handlers | §12 coexistence model |
| `mask_engine.apply()` passthrough path must be removed; full enforcement active | `src/core/mask_engine.py` | §12 |
| Plausibility rules fire on edit commit only — never on file open | `src/validation/rules.py`, call sites | §12, §P-7 |
| `except BaseException:` only in `App.notify()` + top-level hook (unchanged from Ph1) | `src/core/error.py`, `src/main.py` | §6.5 |
| No `pandas` except mismatch reports + comparison logs (unchanged from Ph1) | All Ph2 code | §4 Ph1 restriction (still applies) |
| Argon2id only for password hashing; `hashlib` prohibited for credentials | `src/auth/` | §10 |
| Test modules and test functions must have Google-style docstrings (Ph1 exemption lifted) | `tests/` | §6.4, §12 (G-10) |
| No `# noqa`/`# type: ignore`/`# pylint: disable` without inline comment | Entire `src/` tree | §6.3 (binding from Ph0) |

---

## M-Ph2-0 — Ph2 Foundation (JSON→MySQL Strategy Document)

**Feature branch**: `feature/ph2-foundation`  
**CONSTITUTION**: §12 (Ph2 scope, mandate: first commit of Ph2)  
**OPEN_ITEMS sections**: "Ph2 Sub-Phase Breakdown (§12 mandate)"; "JSON→MySQL Transition Strategy"

### Rationale

The Constitution §12 mandates: *"The documented JSON→MySQL transition strategy is the
first commit of Ph2 — it must be committed to `docs/` before any Ph2 sub-phase begins."*
This is not a suggestion. No feature branch may merge to `develop` until M-Ph2-0 is merged.

The strategy document serves two purposes:
1. **Architecture record**: documents the coexistence model (file-level events → MySQL;
   cell-level events → JSON journals) so that subsequent sub-phases implement consistently.
2. **Driver selection rationale**: the Python MySQL driver decision is a constitutional
   amendment (§4 table update) that must precede any code depending on the driver.

`docs/IMPLEMENTATION_PLAN_PH2.md` (this file) is a companion document but is not itself
the mandated "first commit". `docs/mysql_transition_strategy.md` is the mandated first
commit; this plan document may be committed on the same branch or immediately after.

### Deliverables

1. **`docs/mysql_transition_strategy.md`** — Architecture strategy document. Must be the
   first new file committed on `feature/ph2-foundation` (and therefore the first Ph2 document
   commit on `develop` after `v0.1.0-alpha.2`). Must cover all five prescribed areas:
   - **Coexistence model**: file-level events (open/save/close) → MySQL; cell-level
     events → JSON journals. Both systems exist in Ph2; full replacement of JSON journals
     requires a future constitutional amendment.
   - **Python driver selection rationale**: evaluate `mysql-connector-python` vs `PyMySQL`
     vs `mysqlclient`. Document the chosen driver and elimination rationale for the others
     against: Python 3.12 wheel availability, `python:3.12-slim` build compatibility,
     license (§14.4), maintenance status.
   - **Schema design overview**: minimum Ph2 tables — `file_events` and `workbooks`
     metadata. Primary keys, FK relationships, migration versioning strategy
     (`schema_version` table).
   - **Docker Compose integration plan**: MySQL 8.4.3 service definition; named volume;
     credential sourcing strategy (`.env` dev / Docker secrets production).
   - **Credential management**: approach for dev vs production; `.gitignore` requirements;
     prohibition on hardcoded values.

2. **`docs/OPEN_ITEMS.md`** update — confirm the Ph2 Sub-Phase Breakdown checklist item
   as the active gate tracking list (already populated in the prior session; verify no
   staleness).

3. Merge `feature/ph2-foundation` to `develop` before creating any other Ph2 feature branch.

### Tech notes

- The driver selection in the strategy document is **binding** for M-Ph2-4.1. If further
  evaluation during M-Ph2-4 produces a different conclusion, update the strategy document
  on `feature/mysql-introduction` and update `CONSTITUTION.md §4` in the same commit.
- `docs/IMPLEMENTATION_PLAN_PH2.md` (this file per FN-Ph2-3) is created alongside
  `mysql_transition_strategy.md` on `feature/ph2-foundation` — not a gate blocker
  if created on the same branch commit.

---

## M-Ph2-1 — Schema-Strict Enforcement + Mismatch Report Export

**Feature branch**: `feature/schema-strict-enforcement`  
**CONSTITUTION**: §2.2a, §2.2b (file open; mismatch export), §5 (`schema_validator.py`), §12  
**DEV refs**: DEV-015 (partial — Ph1 deliverable for file-open flow)  
**OPEN_ITEMS sections**: "Schema-strict file rejection (§2.2b)"; "Mismatch report export"

### Rationale

Ph1 implemented a best-effort file-open flow: a schema mismatch could be bypassed or
partially loaded. §12 mandates that Ph2 activates **strict enforcement** — any schema
mismatch is a hard block with no fallback path. The user receives a structured mismatch
report (§2.2b) and may export it to JSON for external review; the file is not opened.

This is a security and data-integrity boundary: allowing schema-mismatched files into
the data model risks silent data corruption and incorrect formula evaluation (§P-7).

### Deliverables

1. **Remove best-effort fallback path** from the file-open flow (`src/core/workbook.py`,
   `src/handlers/project_handler.py`, and any other call site). Any schema mismatch must
   `raise WorkbookError` and abort the load. No partial load; no "continue anyway" prompt.

2. **`src/validation/schema_validator.py` `SchemaValidator`** — full implementation:
   - `validate(workbook: openpyxl.Workbook, template: Template) -> MismatchReport`
   - `MismatchReport` is a typed dataclass (not a bare string) with at minimum:
     - `missing_sheets: list[str]`
     - `extra_sheets: list[str]`
     - `column_mismatches: dict[str, list[str]]` (sheet → list of column descriptions)
     - `has_mismatches: bool` convenience property
   - Validation runs before the workbook object is populated; reject on first category
     detected for each sheet (do not silently skip any category).

3. **Mismatch dialog** (`src/gui/dialogs.py` or equivalent):
   - Presents a structured summary of all mismatch categories.
   - Two action buttons: **Export Report** (save `MismatchReport` as `.json`); **Close**.
   - A "Review" button must not open the file — the file must remain unopened.

4. **Mismatch export** (JSON via `QFileDialog.getSaveFileName`):
   - Output is a structured JSON covering all four `MismatchReport` fields.
   - File saved to user-selected path; no hardcoded default path.

5. **Tests** (5 scenarios minimum):
   - Matching file → opens without error.
   - Missing sheet → `WorkbookError` raised; correct `missing_sheets` entry.
   - Extra sheet → `WorkbookError` raised; correct `extra_sheets` entry.
   - Column mismatch → `WorkbookError` raised; correct `column_mismatches` entry.
   - Export produces valid, structured JSON covering all four categories.

### Tech notes

- `MismatchReport` must be a `dataclasses.dataclass` or `typing.NamedTuple` — not a
  plain `dict`, not a bare string. This enables type-safe access and mypy verification.
- The mismatch dialog must use `QDialog` (`PyQt6.QtWidgets.QDialog`), not `QMessageBox`.
  A `QMessageBox` cannot render a structured multi-category report adequately.
- `pandas` may be used for mismatch report data preparation (§4 Ph1 restriction permits
  it for this purpose). `openpyxl` must be used for the file-read itself.

---

## M-Ph2-2 — Mask Engine Activation

**Feature branch**: `feature/mask-engine-activation`  
**CONSTITUTION**: §5.1 (coordinator contract), §12 (mask engine activation)  
**OPEN_ITEMS sections**: "Mask engine (activating the Ph1 stub)"

### Rationale

The Ph1 `MaskEngine` was a functional passthrough: it accepted rules and returned values
unchanged. §12 mandates that Ph2 **activates full rule evaluation**. Rules are loaded
from the template at file-open time, applied to every cell edit before the edit
commits to the `Workbook` data model, and enforced — not bypassed.

The §5.1 coordinator contract governs the mask engine position in the edit flow:
`Workbook` is the sole caller of `mask_engine.validate_consistency()`.
`MaskEngine.apply()` is called in `src/handlers/` *before* the value reaches `Workbook`.

### Deliverables

1. **`MaskRule` data structure** — defined and documented in
   `src/core/mask_engine.py` or a supporting module. Minimum fields:
   - `field_id: str` — target column/cell identifier.
   - `rule_type: str` — e.g., `"range_check"`, `"allowed_values"`, `"regex"`, `"required"`.
   - `parameters: dict` — rule-type-specific constraints.
   - `error_code: str` — registered `ERR-NNNN` from `docs/error_codes.md`.
   - `block_level: Literal["hard", "soft"]` — Ph2 activates hard blocks only for mask
     rules; soft-warn is reserved for plausibility rules (M-Ph2-3).

2. **`src/core/mask_engine.py` `MaskEngine`** — full implementation of:
   - `load_rules(template_rules: list[MaskRule]) -> None` — compiles and stores rules.
   - `apply(field_id: str, value: Any) -> MaskResult` — evaluates all applicable rules.
   - `MaskResult` dataclass: `passed: bool`, `rule: MaskRule | None`, `message: str`.
   - Passthrough path removed; `NotImplementedError` sentinel removed.

3. **`src/core/template.py`** — attach compiled `MaskRule` objects at load time.
   Rules are sourced from the template's accompanying rule definition module (format
   decision documented in M-Ph2-2.1 of TASKS_PH2.md).

4. **Edit flow** (`src/handlers/`) — invoke `mask_engine.apply()` before accepting any
   cell edit. A hard-block `MaskResult` prevents the edit from reaching `Workbook`.

5. **`docs/error_codes.md`** — register all new `ERR-NNNN` codes introduced by mask
   rule failures.

6. **Tests** — pass and fail case for each rule type; `mask_engine.py` ≥ 80% branch
   coverage individually (G-5).

### Tech notes

- The mask engine's rule definition format (Python module vs JSON vs YAML) must be
  decided and documented *before* writing the engine implementation. See M-Ph2-2.1 in
  TASKS_PH2.md. This decision affects `src/core/template.py` and `src/core/mask_engine.py`
  simultaneously; make the decision on the feature branch before implementing either.
- `Workbook.validate_consistency()` is called *after* `mask_engine.apply()` passes.
  Do not conflate the two: mask rules are per-field constraints; `validate_consistency()`
  is a whole-workbook consistency check (§5.1). Both are required; neither replaces the other.

---

## M-Ph2-3 — Plausibility Rules (Single-Cell / Single-Row)

**Feature branch**: `feature/plausibility-rules`  
**CONSTITUTION**: §8.2 (hard block vs soft warn), §12 (plausibility rules scope)  
**OPEN_ITEMS sections**: "Plausibility rules scope"

### Rationale

§12 explicitly scopes Ph2 plausibility rules to **single-cell and single-row checks only**.
Multi-cell, multi-sheet, and inference-based checks are deferred to Ph3. The §8.2
distinction between hard blocks and soft warnings applies: a hard block prevents the edit;
a soft warning allows the user to confirm and proceed.

Plausibility rules sit *above* the mask engine in the edit flow: they fire after
`mask_engine.apply()` passes, providing a second layer of lightweight semantic validation
without requiring mask-rule configuration per field.

### Deliverables

1. **`src/validation/rules.py`** — plausibility rule interface:
   - `BaseRule` ABC with `evaluate(value: Any, context: dict) -> RuleResult`.
   - `RuleResult` dataclass: `passed: bool`, `severity: Literal["hard", "soft"]`,
     `message: str`, `error_code: str`.
   - `SUM_TOLERANCE` constant (±0.01, §8.2) — sole source of truth for this value.

2. **Four built-in rules** (minimum):
   - `NonNegativeRule` — value ≥ 0 (hard block).
   - `SumConstraintRule` — row sum must not exceed budget cap within `SUM_TOLERANCE`
     (soft warn if within tolerance; hard block if over).
   - `DateOrderRule` — start date must precede end date (hard block).
   - `NonEmptyRule` — mandatory field must not be `None`/empty (hard block).

3. **Edit flow integration** — after `mask_engine.apply()` passes:
   - Hard-block result: same code path as mask engine hard block; edit rejected.
   - Soft-warn result: confirmation dialog (§8.2 soft warning pattern). User confirms
     → edit committed; user cancels → edit rejected, `Workbook` unchanged.

4. **Regression test** — plausibility rules must NOT fire on file open. Test confirms
   loading a workbook with values that would fail `SumConstraintRule` passes silently;
   only subsequent edits trigger the rule.

### Tech notes

- `SUM_TOLERANCE = 0.01` in `src/validation/rules.py` is the **only** permitted location
  for this constant (§8.2 mandate). Any float comparison using a different tolerance value
  is a gate blocker.
- The plausibility rule context dict (`context: dict`) must include at minimum:
  `{"row_budget_cap": float, "row_sum": float}` for `SumConstraintRule`. Define the
  context contract in the docstring of `BaseRule.evaluate()`.
- Soft-warn confirmation dialogs must use `QMessageBox` (appropriate for single-decision
  prompts). Use `QMessageBox.StandardButton.Yes` / `No` buttons.

---

## M-Ph2-4 — MySQL 8.4.3 Introduction

**Feature branch**: `feature/mysql-introduction`  
**CONSTITUTION**: §4 (Technology Stack — MySQL driver update), §5 (`src/db/`), §7.1, §7.2, §12  
**DEV refs**: DEV-012 (`src/database/` legacy directory)  
**FN refs**: FN-Ph2-1 (credentials), FN-Ph2-2 (driver selection)  
**OPEN_ITEMS sections**: "Python MySQL Driver Selection"; "Docker MySQL service"; "MySQL schema"

### Rationale

§12 mandates MySQL 8.4.3 for **metadata and audit persistence** — specifically, every
file open/save/close event is recorded as a database entry. The JSON journal system
continues to handle cell-level events; MySQL handles file-level events. Both coexist in Ph2.

The Ph1 `src/db/` directory contained placeholder stubs that raised `NotImplementedError`.
Ph2 replaces those stubs with full implementations backed by the MySQL service.

### Deliverables

1. **Driver selection + `CONSTITUTION.md §4` update** (first commit on this branch):
   - Evaluate `mysql-connector-python`, `PyMySQL`, `mysqlclient` per the criteria in §4.4.
   - Update `docs/CONSTITUTION.md §4` Technology Stack table with the chosen driver,
     pinned version, and rationale note.
   - **This constitutional update commit must appear before the driver is added to
     `requirements.txt`**. The Constitution is the prerequisite, not the afterthought.
   - Update the driver section in `docs/mysql_transition_strategy.md` if the strategy
     document's draft differs from the final decision.

2. **`requirements.txt`** — add the selected MySQL driver at exact pinned version.
   Confirm `docker build` succeeds under `python:3.12-slim` (C-extension driver:
   ensure build tools are present in `Dockerfile`; document in `Dockerfile` inline comment).

3. **`docker-compose.yml` MySQL service** (M-Ph2-4.4 in TASKS_PH2.md):
   - `mysql:8.4.3` service with named volume, health check, and `depends_on`.
   - All credentials from `.env` / Docker secrets — never hardcoded.
   - `docker-compose.dev.yml` override for development convenience.

4. **`src/db/connection.py` `Connection`** — connection pooling, `get_connection()`
   context manager, environment-variable–only credential sourcing, `WorkbookError`
   mapping from driver exceptions.

5. **`src/db/schema.py` `Schema`** — `create_tables()` (idempotent DDL),
   `run_migrations()`, `schema_version` table for migration tracking. Minimum Ph2 tables:
   `file_events(id, event_type, workbook_path, opened_at, closed_at, username, template_hash)`,
   `workbooks(id, path, template_id, last_opened_at, checksum)`.

6. **`src/db/audit_repository.py` `AuditRepository`** — `record_open()`,
   `record_save()`, `record_close()`. All three wired into file-operation handlers.

7. **Integration tests** — schema idempotent; `record_open/save/close()` each persist
   correct records; test database controlled by environment variable.

8. **`src/database/` legacy migration** — all remaining call sites migrated to `src/db/`;
   `src/database/` removed or clearly deprecated; DEV-012 updated.

### Tech notes

- If `mysqlclient` is selected (C extension): the `Dockerfile` must install `libmysqlclient-dev`
  and build tools. Document this inline in the `Dockerfile`. Include a comment noting that
  if the build environment changes, this requirement must be re-evaluated.
- If `PyMySQL` is selected (pure Python): no build tool changes required; confirm
  `python:3.12-slim` builds cleanly without additional packages.
- Connection pooling should be sized appropriately for a desktop single-user application:
  pool size of 2–5 connections is sufficient. Do not import enterprise-scale configuration.
- The `.env` file is only for **local development**. Production Docker deployments must
  use `docker secrets` or equivalent external secret injection. This distinction must be
  documented in `docker-compose.yml` inline comments.

---

## M-Ph2-5 — Auth Completion (Argon2id + Permissions)

**Feature branch**: `feature/auth-completion`  
**CONSTITUTION**: §10 (Security), §5.1 (auth module contract), §12  
**FN refs**: FN-Ph2-5 (FN-6 — `registered_email` admin flow)  
**OPEN_ITEMS sections**: "Auth & User Identification (Q5.4) — UPDATED"; "Admin/Dev Account Permissions"

### Rationale

Ph1 auth was a no-op stub: `perform_mfa_if_enabled()` returned `True` unconditionally.
§10 mandates Argon2id as the **sole approved algorithm** for credential storage; no other
algorithm may be used. Ph2 activates full verification including:
- Argon2id password verification against the PHC string in `accounts.json`.
- Account lockout after 5 consecutive failures (persisted across restarts).
- TOTP verification via `pyotp` when `mfa_secret` is non-null.
- Admin/dev/user permission model enforced at GUI entry points.

The permission model must be **defined and documented** (§12 gate criterion G-8) before
the Ph2 gate — not merely sketched. This is a security gate criterion.

### Deliverables

1. **`src/auth/__init__.py` `authenticate()`** — full Argon2id verification:
   - Loads `accounts.json` via `ConfigReader`.
   - Uses `argon2-cffi` `PasswordHasher.verify(hash, password)`.
   - Increments `mfa_cooldown_failures` on failure; enforces lockout at 5.
   - Lockout state persisted in `accounts.json`; survives application restart.
   - On success: resets `mfa_cooldown_failures` to 0.

2. **`perform_mfa_if_enabled(account: dict) -> bool`** — full implementation:
   - `null` `mfa_secret` → return `True` (no MFA configured).
   - Non-null `mfa_secret` → prompt for TOTP; verify via `pyotp.TOTP(secret).verify(code)`.
   - Return `True` on success; `False` on failure.

3. **Admin/dev/user permission matrix** — documented in `docs/OPEN_ITEMS.md` as a new
   subsection "Admin/Dev Permission Model (Ph2)":
   - **`admin`**: create/delete accounts, change `registered_email`, access devtools panel,
     force-release stale locks.
   - **`dev`**: access devtools panel; cannot manage accounts.
   - **`user`**: standard file open/edit/save; no admin or devtools access.
   Enforced via role checks at relevant GUI entry points and handlers.

4. **`registered_email` admin flow** (`src/gui/auth/user_admin_dialog.py`) — admin can
   set/change `registered_email` for any account via the User Management panel
   (Preferences → Administration → User Management). FN-Ph2-5 (FN-6) closed.

5. **Auth tests** (5 scenarios minimum per TASKS_PH2):
   - Correct password → `True`; `mfa_cooldown_failures` reset.
   - Wrong password → `False`; `mfa_cooldown_failures` incremented.
   - 5th consecutive failure → account enters locked state (persisted).
   - MFA bypassed when `mfa_secret` is `null`.
   - TOTP verified (mock `pyotp`) when `mfa_secret` is non-null.

### Tech notes

- `argon2-cffi` must be the **only** library used for credential hashing. No SHA-256,
  no bcrypt, no `hashlib` for passwords. This is a hard security constraint (§10).
- Account lockout state (`is_locked: bool` or equivalent field) must be stored in
  `accounts.json`, not in application memory. Memory-only lockout state is bypassed by
  restarting the application — a security vulnerability.
- The TOTP secret (`mfa_secret`) is a Base32 string (RFC 4226). Validate that the
  stored secret is valid Base32 before attempting verification to avoid a crash on
  corrupted config.
- The `registered_email` field is a metadata field only at this stage (Ph2). No email
  delivery is implemented; the field is for administrative record-keeping.
  Do not implement SMTP or any outbound email dependency at Ph2.

---

## M-Ph2-6 — Stale-Lock Detection and Healing

**Feature branch**: `feature/stale-lock-detection`  
**CONSTITUTION**: §6.6 (file locking), §8.4 (startup heal), §9 (startup checklist step 5), §12  
**DEV refs**: DEV-004 (open since Ph0 — resolved here)  
**FN refs**: FN-Ph2-4 (FN-5 — heartbeat mechanism)  
**OPEN_ITEMS sections**: "Stale-lock detection (DEV-004)"; "Heartbeat mechanism (FN-5)"

### Rationale

DEV-004 has been open since Ph0. Startup checklist step 5 has displayed
`⚠️ INTENTIONALLY SKIPPED` since its introduction in Ph1 M9 — this is the Ph1 deliverable.
Ph2 activates full stale-lock detection.

The key technical challenge: `.lock` file `locked_at` timestamps reflect when the lock
was *created*, not whether the locking process is still alive. Instance registration files
in `runtime/instances/` with a continuously updated `last_heartbeat` field provide liveness
evidence. Stale-lock detection combines both: a `.lock` file is stale if its corresponding
instance registration file either does not exist or has a `last_heartbeat` older than
`STALE_LOCK_TTL` seconds.

Per §6.6: stale-lock detection uses the `lock_timeout` of the healing user; if no user
is authenticated yet (pre-auth heal), the system-wide default of 30 minutes is used.

### Deliverables

1. **Instance heartbeat** (`runtime/instances/<pid>.json`):
   - Written on startup: `{"pid": <pid>, "started_at": "<ISO8601>", "last_heartbeat": "<ISO8601>"}`.
   - Updated every 30 seconds by a daemon background thread.
   - Deleted on clean shutdown.
   - `runtime/instances/` directory created by startup heal if absent (§8.4).

2. **`src/core/heal.py` `HealLog`** — stale-lock methods:
   - `detect_stale_locks() -> list[Path]` — finds instance registration files with
     `last_heartbeat` older than `STALE_LOCK_TTL`.
   - `heal_stale_lock(path: Path) -> None` — force-removes stale registration file;
     logs at WARNING.
   - `STALE_LOCK_TTL` constant: defined in `src/config/defaults.py` (default: 90 seconds).

3. **`docker-compose.yml` + `docker-compose.dev.yml`** — set `ENABLE_STALE_LOCK_CHECK=true`
   (replaces the Ph1 `false` / empty setting).

4. **Startup checklist step 5 activation**:
   - When `ENABLE_STALE_LOCK_CHECK=true`: run `detect_stale_locks()`; for each stale
     lock, display a heal dialog and log at WARNING.
   - When `ENABLE_STALE_LOCK_CHECK=false`: preserve Ph1 `⚠️ INTENTIONALLY SKIPPED`
     display (backward-compatible; for environments that disable the check).

5. **DEV-004 closure** — mark `resolution_status = resolved` in `docs/deviations.md`.

6. **Tests**:
   - Instance registration file written on startup; deleted on clean shutdown.
   - Stale heartbeat detected after `STALE_LOCK_TTL` seconds have elapsed.
   - Heel event removes stale file and emits WARNING log entry.

### Tech notes

- The heartbeat thread is a `threading.Thread(daemon=True)` which means it does not
  block application exit. This is intentional — the shutdown handler deletes the
  instance file explicitly; the daemon thread stopping on exit is acceptable.
- Do not use `threading.Timer` for the heartbeat loop — it schedules a one-shot
  callback. Use a daemon thread with a `while not stop_event.is_set(): time.sleep(30)`
  loop and a `threading.Event` for clean shutdown signalling.
- MySQL (M-Ph2-4) is the *preferred* persistence layer for heartbeat timestamps, but
  the heartbeat file mechanism (`runtime/instances/<pid>.json`) must work even if
  MySQL is unavailable at startup. Design the file-based path as the primary path;
  MySQL can optionally mirror the heartbeat record.
- Per §6.6: "the user is notified via both a dialog (presented at startup) and a
  persistent banner in the main window, identifying which file's lock was cleared
  and from which instance/session." Both notification surfaces must be implemented.

---

## M-Ph2-7 — Test Docstrings and Coverage Sweep

**Feature branch**: `feature/test-docstrings-coverage`  
**CONSTITUTION**: §6.2 (coverage), §6.4 (docstrings — Ph1 exemption lifted), §12 (G-4, G-10)  
**OPEN_ITEMS sections**: "Test module docstrings (§6.4 Ph1 exemption)"; "Coverage ≥ 80%"

### Rationale

Ph1 explicitly exempted test modules and test functions from the §6.4 docstring gate
criterion. §12 removes this exemption at the Ph2 gate: all `tests/` modules and all
`test_*` functions must have Google-style docstrings before `v0.1.0-beta.1` is tagged.

This milestone may run **in parallel with any other Ph2 sub-phase** — it has no functional
dependencies on M-Ph2-1 through M-Ph2-6. It is separated into its own branch to allow
the coverage sweep to target the final codebase state rather than an incomplete one;
however, it can begin as soon as M-Ph2-0 is merged and can be updated as new tests are
added by other branches.

### Deliverables

1. **Test module docstrings** — all `tests/**/*.py` files get a module-level docstring:
   ```python
   """Tests for <module under test>.

   Covers: <brief scope statement — one sentence>.
   """
   ```

2. **Test function docstrings** — all `test_*` functions get a one-line docstring:
   ```python
   def test_mask_engine_rejects_out_of_range():
       """Verify MaskEngine raises hard block when value exceeds range_check rule."""
   ```

3. **Coverage sweep** — run `python -m pytest --cov=src --cov-branch --cov-report=term-missing`.
   For any module below 80% branch coverage:
   - Add targeted tests (preferred path); or
   - Document a justified exemption in `pytest.ini` with an inline comment explaining
     why the module cannot reach 80% (never silent omission).

4. **Static analysis confirmation** — run `python run_static_analysis.py`. No new
   violations introduced by docstring or test additions.

### Tech notes

- Google-style test docstrings follow the simplified form (one sentence stating what is
  verified). Do not write "This function tests..." — write "Verify that...".
- Coverage exemptions in `pytest.ini` must include the module path and a reason comment.
  Pattern: `[tool:pytest] # Excluded: src/utils/strings.py — constants only, no branches`.
  Never use a bare `omit =` without an adjacent comment.

---

## M-Ph2-8 — Gate Verification, Version Bump, and Tag

**Feature branch**: `feature/ph2-gate`  
**CONSTITUTION**: §11 (versioning), §12 (Ph2 gate criteria)  
**FN refs**: FN-Ph2-6 (FN-7 — Trivy CVE scanning — must be before Beta)  
**OPEN_ITEMS sections**: "Performance Benchmarks"; "CVE Scan Baseline"; all Ph2 gate items

### Rationale

M-Ph2-8 is the integration gate: it verifies, documents, and locks all Ph2 deliverables
before the `v0.1.0-beta.1` tag is applied to `master`. Three unique deliverables live
exclusively in this milestone (not assigned to earlier branches):
1. **Performance benchmarks defined and committed** — a §12 mandatory gate criterion;
   Ph3 cannot proceed without them.
2. **Dockerfile build checksum activation** — deferred from Ph1 (Q7.4); must be in place
   before Beta distribution.
3. **Trivy CVE scan** — must be zero CRITICAL/HIGH before any out-of-house Beta test.

### Deliverables

1. **Performance benchmarks** — measure on the reference machine and commit to
   `docs/OPEN_ITEMS.md` under "Performance Benchmarks — Defined at Ph2 Gate (§12)":
   - **Startup time**: cold start (`docker compose up`) → first interactive frame (ms).
   - **File-open latency**: user click → first editable cell rendered.
     Document the reference workbook (sheet count, row count, column count, file size).
   - **Maximum tested file size**: largest `.xlsx` opened without error or OOM;
     report full properties.
   These values become the **target benchmarks** for the Ph3 gate (§12 Ph3 gate criterion).

2. **Dockerfile build checksum activation** (Q7.4 — deferred from Ph1 M12):
   - Activate `ARG SRC_ARCHIVE_SHA256` and the commented-out validation `RUN` block in
     `Dockerfile` (placeholder committed at Ph0 M0-6.1).
   - Scope: base image digest + `requirements.txt` SHA-256 + source archive SHA-256.
   - Inline comments documenting the checksum computation method.

3. **Trivy CVE scan**:
   - Integrate Trivy into `run_static_analysis.py` (or a dedicated `Makefile` target).
   - Run `trivy image projectbudgetinator-1-app`.
   - Zero CRITICAL/HIGH at gate (hard criterion; gate blocked if any remain).
   - Document the clean scan result in `docs/OPEN_ITEMS.md`:
     "Security — CVE Scan Baseline (Ph2 gate — YYYY-MM-DD)".
   - Close FN-Ph2-6 (FN-7) in Floating Notes.

4. **Ph2 gate criteria re-verification** — populate the gate table in TASKS_PH2.md
   M-Ph2-8.4 with ✅ for all 12 criteria before applying the version tag.

5. **Static analysis clean run** — `python run_static_analysis.py`. All tools pass;
   no new regressions. Existing pre-baseline failures are acceptable; new ones are not.

6. **`bumpver update`** — advance version to `v0.1.0-beta.1`:
   ```
   python -m bumpver update --tag beta --tag-num 1
   ```
   Verify `src/version.py __version__ = "0.1.0-beta.1"` and `pyproject.toml version = "0.1.0-beta.1"`.

7. **Tag and push**:
   ```
   git checkout master
   git merge develop
   git tag v0.1.0-beta.1
   git push origin master --tags
   ```

### Tech notes

- Benchmarks are measures of the **current performance**, not aspirational targets for Ph2.
  They define **baselines** that the Ph3 gate criterion is measured against. If Ph3 features
  degrade performance, those regressions must be resolved before the Ph3 gate.
- Trivy must be installed in CI or as a local developer tool; it is **not** installed
  inside the application Docker container. Add it to `requirements-dev.txt` or document
  the host installation procedure in `README.md`.
- The Dockerfile build checksum validation (`ARG SRC_ARCHIVE_SHA256`) creates a build-time
  assertion, not a runtime check. Document clearly in `Dockerfile` inline comments how to
  regenerate the hash when `requirements.txt` changes.

---

*Last updated: 2026-03-25 (generated at Ph2 activation; IMPLEMENTATION_PLAN_PH2.md created)*  
*Governed by: `docs/CONSTITUTION.md` v0.1.0-alpha.2*  
*Companion task list: `docs/TASKS_PH2.md`*  
*Cross-referenced: `docs/deviations.md` (DEV-004, DEV-012, DEV-015), `docs/OPEN_ITEMS.md` (all Ph2 gate criteria)*
