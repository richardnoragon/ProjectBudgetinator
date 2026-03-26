# ProjectBudgetinator — Phase 2 Actionable Task List

**Target version**: `v0.1.0-beta.1`  
**Source plan**: `docs/IMPLEMENTATION_PLAN_PH2.md`  
**Generated**: 2026-03-25  
**Ph2 gate**: OPEN — target tag `v0.1.0-beta.1` on `master`

---

## How to Use This File

Work through milestones in dependency order per the critical path:

`M-Ph2-0` → `{M-Ph2-1, M-Ph2-2, M-Ph2-4, M-Ph2-5, M-Ph2-7}` → `M-Ph2-3` (after M-Ph2-2) + `M-Ph2-6` (after M-Ph2-4) → `M-Ph2-8`

M-Ph2-1, M-Ph2-2, M-Ph2-4, M-Ph2-5, and M-Ph2-7 may execute in parallel after M-Ph2-0.
M-Ph2-3 depends on M-Ph2-2 (mask engine must be active before plausibility layer builds on top).
M-Ph2-6 depends on M-Ph2-4 (MySQL available as preferred heartbeat persistence layer).

Each milestone runs on a dedicated feature branch (`feature/<name>`). All branches merge
into `develop`; no direct commits to `develop` or `master`. Each merge commit body must
include: `Reviewed: §6.7 checklist passed.`

Mark items `[x]` as you complete them. Do **not** skip acceptance criteria checks.

---

## ⚠️ MANDATORY PREREQUISITE — Read Before Starting Any Sub-Phase

The Constitution (§12) mandates: **"The documented JSON→MySQL transition strategy is
the first commit of Ph2 — it must be committed to `docs/` before any Ph2 sub-phase
begins."**

`M-Ph2-0` is not optional. No feature branch work may begin until M-Ph2-0 is merged
to `develop`.

---

## M-Ph2-0 — Ph2 Foundation (JSON→MySQL Strategy Document)

**Feature branch**: `feature/ph2-foundation`  
**Dependency**: None — start here. Must be merged before any other Ph2 sub-phase.  
**Resolves**: §12 OPEN_ITEMS mandate ("first commit of Ph2"); "Ph2 Sub-Phase Breakdown" item

- [x] **M-Ph2-0.1** — Create `docs/mysql_transition_strategy.md` as the first file
  committed on this branch. The document must cover:
  - **Coexistence model**: file-level events (open/save/close) → MySQL; cell-level
    events → JSON journals. Both systems coexist in Ph2; full replacement requires a
    future constitutional amendment.
  - **Python driver selection rationale**: evaluate `mysql-connector-python` vs
    `PyMySQL` vs `mysqlclient` against Python 3.12 compatibility, wheel availability,
    license, and maintenance status. Document the chosen driver and elimination
    rationale for the others.
  - **Schema design overview**: tables required in Ph2 (`file_events`, `workbooks`
    metadata at minimum); primary keys, foreign key relationships, migration strategy.
  - **Docker Compose integration plan**: how the MySQL 8.4.3 service is added to
    `docker-compose.yml`; volume for data persistence; environment variable strategy
    for credentials.
  - **Credential management**: MySQL credentials must not be hardcoded; approach
    for dev (environment variables) vs production (Docker secrets).
  > **[DONE 2026-03-26]** `docs/mysql_transition_strategy.md` created on
  > `feature/ph2-foundation`. Selected driver: **PyMySQL** (MIT). Open items raised:
  > OI-Ph2-MySQL-01, OI-Ph2-MySQL-02, OI-Ph2-MySQL-03, OI-Ph2-Cred-01, OI-Ph2-Cred-02.

- [ ] **M-Ph2-0.2** — Commit `docs/mysql_transition_strategy.md` to
  `feature/ph2-foundation` and merge to `develop` before any other Ph2 feature
  branch is created or merged.

- [ ] **M-Ph2-0.3** — Confirm `docs/OPEN_ITEMS.md` Ph2 gate criteria checklist
  (under "Ph2 Sub-Phase Breakdown") is the active working tracking list for Ph2.

**Acceptance check**:
- [ ] `docs/mysql_transition_strategy.md` exists in `develop` history as the **first**
  new-file commit after the Ph1 gate tag
- [ ] Document covers all five points in M-Ph2-0.1
- [ ] No other Ph2 feature branch has been merged before this branch
- [ ] `docs/OPEN_ITEMS.md` Ph2 gate criteria list is confirmed as working checklist

---

## M-Ph2-1 — Schema-Strict Enforcement + Mismatch Report Export

**Feature branch**: `feature/schema-strict-enforcement`  
**Dependency**: M-Ph2-0.  
**Resolves**: §12 "schema-strict file rejection"; §2.2b mismatch dialog + export; DEV-015 (partial)

> The Ph1 file-open flow attempted a best-effort open on schema mismatch. Ph2 activates
> strict enforcement: any schema mismatch is a hard block with no fallback path.

### M-Ph2-1 — Strict file rejection

- [ ] **M-Ph2-1.1** — In the file open flow (`src/core/workbook.py` and call sites in
  `src/handlers/`), remove any best-effort fallback path. Any schema mismatch must
  raise `WorkbookError` and abort the open — no partial load, no prompt to continue.

- [ ] **M-Ph2-1.2** — Ensure `src/core/template.py` schema validation runs before the
  workbook object is populated. Reject on first mismatch detected (do not silently skip).

- [ ] **M-Ph2-1.3** — Implement `src/validation/schema_validator.py` `SchemaValidator`
  fully:
  - Compare loaded file schema against template definition.
  - Report: which sheet names differ, which column headers are missing/extra/reordered,
    which column data types mismatched. Structural mismatches reported first, then type
    mismatches (§2.2b rule).
  - Return a structured `MismatchReport` dataclass — not a bare string.

### M-Ph2-1 — Mismatch dialog + export (§2.2b)

- [ ] **M-Ph2-1.4** — Implement the mismatch dialog in `src/gui/dialogs.py` (or
  equivalent):
  - Displays the `MismatchReport` — sheet/column/type differences clearly presented.
  - Two actions only: "Review" (closes dialog after reading; does NOT open the file)
    and "Cancel".

- [ ] **M-Ph2-1.5** — Implement mismatch report export to JSON:
  - User may export the mismatch report as a `.json` file via a file-save dialog.
  - Export covers all mismatch categories (structural + type mismatches).
  - JSON format: structured array of mismatch objects with `category`, `sheet`,
    `column`, `expected`, `actual` fields at minimum — not a flat string dump.

- [ ] **M-Ph2-1.6** — Write tests for mismatch detection and export:
  - Matching file → opens without error.
  - Missing sheet → hard block.
  - Column header mismatch → hard block.
  - Column type mismatch → hard block; reported after structural mismatches.
  - Export produces valid, structured JSON covering all categories.

**Acceptance check**:
- [ ] Opening a schema-mismatched file raises `WorkbookError`; no fallback path exists
- [ ] `MismatchReport` is a typed dataclass or NamedTuple (not a bare string)
- [ ] Mismatch dialog presents all categories; "Review" does NOT open the file
- [ ] Export produces valid, structured JSON covering all mismatch categories
- [ ] All 5 test scenarios from M-Ph2-1.6 pass
- [ ] No regression on matching-file open

---

## M-Ph2-2 — Mask Engine Activation

**Feature branch**: `feature/mask-engine-activation`  
**Dependency**: M-Ph2-0.  
**Resolves**: §12 "mask engine (activating the Ph1 stub)"

> The Ph1 mask engine was a functional passthrough: it accepted rules and returned
> values unchanged without raising `NotImplementedError`. Ph2 activates full rule
> evaluation — rules are loaded, applied, and enforced.

- [ ] **M-Ph2-2.1** — Design and document the mask rule data structure. A `MaskRule`
  must specify at minimum:
  - Target: sheet + column (or cell range).
  - Rule type: one of `{required, type_check, range_check, lookup, formula_result}`
    (extend as needed per template requirements).
  - Parameters: type-specific (e.g., `min`/`max` for range, `allowed_values` for
    lookup).
  - Error code: `ERR-NNNN` from `docs/error_codes.md`. Add any new codes to
    `docs/error_codes.md` as part of this task.

- [ ] **M-Ph2-2.2** — Implement `src/core/mask_engine.py` `MaskEngine` fully:
  - `load_rules(template_rules: list[MaskRule]) -> None` — loads rules from the
    template definition at template-load time.
  - `apply(sheet: str, column: str, value: Any) -> MaskResult` — evaluates value
    against all applicable rules; returns `MaskResult` (passed/failed + error detail).
  - `apply_row(sheet: str, row: dict[str, Any]) -> list[MaskResult]` — convenience
    batch method for a full row.
  - No passthrough fallback: if a rule fails, `MaskResult.passed` is `False`; the
    caller decides whether to hard-block or soft-warn per §8.2.

- [ ] **M-Ph2-2.3** — Update `src/core/template.py` to attach compiled `MaskRule`
  objects to the template at load time. Rules are sourced from the template's rule
  definition module/file (coordinate storage format with M-Ph2-2.1).

- [ ] **M-Ph2-2.4** — Update the edit flow in `src/handlers/` to invoke
  `mask_engine.apply()` before accepting a cell edit. A hard-block `MaskResult` must
  prevent the edit from committing to the data model.

- [ ] **M-Ph2-2.5** — Write tests for every rule type defined in M-Ph2-2.1:
  - Pass case and fail case for each rule type.
  - Row-level batch apply test.
  - Hard-blocked edit does not reach `Workbook` data model.
  - Coverage ≥ 80% for `src/core/mask_engine.py`.

**Acceptance check**:
- [ ] `MaskEngine.apply()` enforces all defined rule types; passthrough path removed
- [ ] Hard-block result prevents edit from committing to `Workbook`
- [ ] Every rule type has both a pass and a fail test
- [ ] `docs/error_codes.md` updated with all new `ERR-NNNN` codes for mask rule failures
- [ ] Coverage ≥ 80% for `src/core/mask_engine.py`

---

## M-Ph2-3 — Plausibility Rules

**Feature branch**: `feature/plausibility-rules`  
**Dependency**: M-Ph2-2 (mask engine must be active; plausibility builds on top).  
**Resolves**: §12 "plausibility rules (lightweight single-cell/single-row checks)"

> §12 defines scope: **single-cell and single-row only**. Multi-cell/multi-sheet
> inference-based validation is Ph3. Hard-block (invalid, must correct) vs soft-warn
> (acceptable with user confirmation) per §8.2.

- [ ] **M-Ph2-3.1** — Define the plausibility rule interface in `src/validation/rules.py`:
  - `BaseRule` ABC with `evaluate(value: Any, context: dict) -> RuleResult`.
  - `RuleResult` dataclass: `passed: bool`, `severity: Literal["hard", "soft"]`,
    `message: str`, `error_code: str`.
  - Implement at least the following built-in rules:
    - `NonNegativeRule` — value must be ≥ 0 (hard block).
    - `SumConstraintRule` — value must not cause row sum to exceed budget cap, within
      `SUM_TOLERANCE` (§8.2 — sourced from `src/validation/rules.py` constant; soft
      warn if within tolerance, hard block if over).
    - `DateOrderRule` — start date must precede end date (hard block).
    - `NonEmptyRule` — mandatory field must not be `None`/empty (hard block).

- [ ] **M-Ph2-3.2** — Integrate plausibility rules into the edit flow:
  - After mask engine `apply()` passes, run applicable plausibility rules.
  - Hard-block result: prevent edit commit (same code path as mask engine hard block).
  - Soft-warn result: display a confirmation dialog. User may override to commit, or
    cancel to reject.

- [ ] **M-Ph2-3.3** — Write tests for each built-in rule (pass, fail-hard, fail-soft
  where applicable). Test the soft-warn override flow:
  - User confirms → edit committed.
  - User cancels → edit rejected; workbook unchanged.

- [ ] **M-Ph2-3.4** — Confirm plausibility rules do NOT fire on file open — only on
  cell edit commit. Add a regression test for this.

**Acceptance check**:
- [ ] All four built-in rules implemented with pass and fail cases tested
- [ ] Soft-warn override flow tested (confirm → commit; cancel → reject)
- [ ] Plausibility rules do NOT fire on file open (regression test present)
- [ ] `SUM_TOLERANCE` constant sourced from `src/validation/rules.py` (§8.2)

---

## M-Ph2-4 — MySQL Introduction

**Feature branch**: `feature/mysql-introduction`  
**Dependency**: M-Ph2-0 (strategy document must exist first).  
**Resolves**: §12 "MySQL 8.4.3 introduction"; `src/db/` full implementation; §4
Constitution update (driver); OPEN_ITEMS "Python MySQL Driver Selection"

> **Constitution update prerequisite** (§4): The Python MySQL driver must be selected
> and the §4 Technology Stack table updated in `docs/CONSTITUTION.md` **before** the
> driver is added to `requirements.txt`. The constitutional update is the prerequisite
> commit on this branch.

### M-Ph2-4 — Driver selection + Constitution update

- [ ] **M-Ph2-4.1** — Evaluate Python MySQL drivers for Python 3.12 compatibility and
  select one (decision from M-Ph2-0.1 draft — confirm here):
  - `mysql-connector-python` (Oracle-maintained; pure Python option; GPL/commercial).
  - `PyMySQL` (pure Python; MIT license; no system dependencies).
  - `mysqlclient` (C extension wrapper; fastest but requires build toolchain in Docker).
  Document the selected driver and elimination rationale in
  `docs/mysql_transition_strategy.md` (update the driver section committed in M-Ph2-0.1).

- [ ] **M-Ph2-4.2** — Update `docs/CONSTITUTION.md` §4 Technology Stack table: add the
  selected driver row with name, pinned version, and rationale note. **This
  constitutional update commit must appear on `feature/mysql-introduction` before the
  driver is added to `requirements.txt`.** The Constitution is the prerequisite.

- [ ] **M-Ph2-4.3** — Add the selected MySQL driver to `requirements.txt` (pinned exact
  version). Rebuild the Docker image to confirm the driver installs cleanly under
  `python:3.12-slim`.

### M-Ph2-4 — Docker MySQL service

- [ ] **M-Ph2-4.4** — Add a `mysql` service to `docker-compose.yml`:
  - Image: `mysql:8.4.3`.
  - Named volume for data persistence (`mysql_data:/var/lib/mysql`).
  - Environment variables: `MYSQL_ROOT_PASSWORD`, `MYSQL_DATABASE`, `MYSQL_USER`,
    `MYSQL_PASSWORD` — sourced from a `.env` file or Docker secrets (never hardcoded;
    `.env` must be present in `.gitignore`).
  - Health check: `mysqladmin ping -h localhost`.
  - Application service `depends_on` with `condition: service_healthy`.

- [ ] **M-Ph2-4.5** — Update `docker-compose.dev.yml` to override MySQL credentials for
  development convenience. Confirm `docker-compose.dev.yml` is `.gitignore`-listed if
  it contains any credentials.

### M-Ph2-4 — `src/db/` full implementation

- [ ] **M-Ph2-4.6** — Implement `src/db/connection.py` `Connection`:
  - Connection pooling using the selected driver's pool API.
  - `get_connection() -> ContextManager` — yields a connection; commits on clean exit,
    rolls back on exception.
  - Reads credentials from environment variables exclusively (never hardcoded).
  - Raises `WorkbookError` (mapped from driver exceptions) on connection failure.

- [ ] **M-Ph2-4.7** — Implement `src/db/schema.py` `Schema`:
  - `create_tables() -> None` — idempotent DDL for all Ph2 tables.
  - `run_migrations() -> None` — applies pending schema migrations.
  - Minimum Ph2 tables:
    - `file_events(id, event_type, workbook_path, opened_at, closed_at, username,
      template_hash)`.
    - `workbooks(id, path, template_id, last_opened_at, checksum)`.
  - Migration versioning: a `schema_version` table tracks applied migration IDs.

- [ ] **M-Ph2-4.8** — Implement `src/db/audit_repository.py` `AuditRepository`:
  - `record_open(workbook_path: str, username: str, template_hash: str) -> None`.
  - `record_save(workbook_path: str, username: str) -> None`.
  - `record_close(workbook_path: str, username: str) -> None`.
  - All three methods called from respective file-operation handlers.

- [ ] **M-Ph2-4.9** — Wire `AuditRepository` into the file open, save, and close flows
  (`src/handlers/project_handler.py` and related). Every open/save/close must produce
  a `file_events` record.

- [ ] **M-Ph2-4.10** — Write integration tests for `src/db/`:
  - Schema creation is idempotent (run `create_tables()` twice; no error).
  - `record_open/save/close()` each persist correct records; verify via a SELECT.
  - Tests use a dedicated test database (environment variable controlled); not the dev
    database.

- [ ] **M-Ph2-4.11** — Remove or clearly deprecate `src/database/` legacy directory.
  Migrate all remaining call sites to `src/db/`. Update DEV-012 if not already fully
  resolved.

**Acceptance check**:
- [ ] §4 Technology Stack table updated in `CONSTITUTION.md` (constitutional commit
  merged before driver appears in `requirements.txt`)
- [ ] `docker-compose.yml` MySQL service with health check; app `depends_on` MySQL
- [ ] MySQL credentials never hardcoded; environment variable / Docker secret sourced
- [ ] `src/db/connection.py`, `schema.py`, `audit_repository.py` fully implemented (no
  `NotImplementedError`)
- [ ] Schema migrations idempotent; `schema_version` table tracks applied migrations
- [ ] File open/save/close all produce `file_events` records (integration test passes)
- [ ] `src/database/` legacy directory removed or deprecated; all call sites on `src/db/`

---

## M-Ph2-5 — Auth Completion (Argon2id + Permissions)

**Feature branch**: `feature/auth-completion`  
**Dependency**: M-Ph2-0.  
**Resolves**: OPEN_ITEMS "Auth & User Identification (Q5.4)"; FN-6 (`registered_email`
admin flow); §10 full implementation

> Ph1 auth was a no-op stub: `perform_mfa_if_enabled()` returned `True`
> unconditionally. Ph2 implements the full Argon2id verification and defines the
> admin/dev/user permission model.

- [ ] **M-Ph2-5.1** — Implement Argon2id password verification in `src/auth/__init__.py`:
  - Use `argon2-cffi` (add to `requirements.txt` if absent, pinned exact version).
  - `authenticate(username: str, password: str) -> bool` — loads `accounts.json`,
    hashes the supplied password with Argon2id (using the stored salt in the PHC
    string), compares against stored hash.
  - On failure: increment `mfa_cooldown_failures` in `accounts.json`; enforce account
    lockout after 5 consecutive failures (log at WARNING; show error dialog). Lockout
    state must persist across application restarts.
  - On success: reset `mfa_cooldown_failures` to 0.

- [ ] **M-Ph2-5.2** — Implement `perform_mfa_if_enabled(account: dict) -> bool` fully:
  - If `mfa_secret` is `null`: return `True` (no MFA configured).
  - If `mfa_secret` is non-null: prompt user for TOTP code; verify against
    `mfa_secret` using the `pyotp` library (add to `requirements.txt` if absent,
    pinned exact version). Return `True` on success, `False` on failure.

- [ ] **M-Ph2-5.3** — Define and document the admin / dev / user permission model.
  Add a new section "Admin/Dev Permission Model" to `docs/OPEN_ITEMS.md` with the
  definitive permissions matrix. Minimum distinctions:
  - **`admin`**: create/delete user accounts; change `registered_email`; access
    developer tools panel; force-release stale locks.
  - **`dev`**: access developer tools panel; cannot manage accounts.
  - **`user`**: standard file open/edit/save; no admin or devtools access.
  Enforce these distinctions in the relevant GUI entry points and handlers.

- [ ] **M-Ph2-5.4** — Implement `registered_email` admin flow (FN-6):
  - An admin can set/change `registered_email` for any account via the user admin
    panel (`src/gui/auth/user_admin_dialog.py`).
  - UI location confirmed and documented (close FN-6 in Floating Notes).

- [ ] **M-Ph2-5.5** — Write auth tests:
  - Correct password → `authenticate()` returns `True`.
  - Wrong password → returns `False`; `mfa_cooldown_failures` incremented.
  - 5th consecutive failure → account enter locked state.
  - MFA bypassed when `mfa_secret` is `null`.
  - TOTP verified (mock `pyotp`) when `mfa_secret` is non-null.

**Acceptance check**:
- [ ] `authenticate()` uses Argon2id; no plaintext comparison anywhere
- [ ] Account lockout after 5 consecutive failures; `mfa_cooldown_failures` persisted
- [ ] `perform_mfa_if_enabled()` is no longer a passthrough; TOTP verified when `mfa_secret` non-null
- [ ] Admin/dev/user permission matrix documented in `docs/OPEN_ITEMS.md`
- [ ] `registered_email` admin flow implemented in `src/gui/auth/user_admin_dialog.py`
- [ ] FN-6 marked resolved in Floating Notes

---

## M-Ph2-6 — Stale-Lock Detection and Healing

**Feature branch**: `feature/stale-lock-detection`  
**Dependency**: M-Ph2-0; M-Ph2-4 recommended (MySQL available for heartbeat timestamp
persistence — heartbeat CAN use file-based storage if MySQL unavailable at startup,
but MySQL is the preferred persistence layer).  
**Resolves**: DEV-004; FN-5 (heartbeat); §6.6; §8.4 startup step 5; §9 startup checklist

> DEV-004 has been open since Ph0. Startup checklist step 5 is currently displayed as
> `INTENTIONALLY SKIPPED`. Ph2 activates full detection and healing.

### M-Ph2-6 — Heartbeat mechanism (FN-5 prerequisite)

- [ ] **M-Ph2-6.1** — Implement instance heartbeat for `runtime/instances/`:
  - On startup, write an instance registration file:
    `runtime/instances/<pid>.json` with
    `{"pid": <pid>, "started_at": "<ISO8601>", "last_heartbeat": "<ISO8601>"}`.
  - A background thread (daemon) updates `last_heartbeat` every 30 seconds.
  - On clean shutdown, delete the instance registration file.

- [ ] **M-Ph2-6.2** — Implement stale instance detection in `src/core/heal.py`:
  - `HealLog.detect_stale_locks() -> list[Path]` — finds instance registration files
    in `runtime/instances/` whose `last_heartbeat` is older than `STALE_LOCK_TTL`
    seconds.
  - `STALE_LOCK_TTL` constant defined in `src/config/defaults.py` (default: 90 seconds
    — 3× the heartbeat interval of 30 seconds).
  - `HealLog.heal_stale_lock(path: Path) -> None` — force-removes the stale
    registration file and logs the heal event at WARNING.

### M-Ph2-6 — Startup checklist step 5 activation

- [ ] **M-Ph2-6.3** — In `docker-compose.yml` and `docker-compose.dev.yml`, set
  `ENABLE_STALE_LOCK_CHECK=true`.

- [ ] **M-Ph2-6.4** — In the startup integrity check flow:
  - When `ENABLE_STALE_LOCK_CHECK=true`: run `detect_stale_locks()`; for each stale
    lock, display a heal dialog offering to force-release. Log at WARNING.
  - When `ENABLE_STALE_LOCK_CHECK=false`: display `⚠️ INTENTIONALLY SKIPPED` (the
    existing Ph1 behaviour — preserved for environments where the check is disabled).

- [ ] **M-Ph2-6.5** — Remove the hard-coded `INTENTIONALLY SKIPPED` as the only path
  for step 5; replace with the conditional logic from M-Ph2-6.4.

- [ ] **M-Ph2-6.6** — Mark DEV-004 `resolution_status = resolved` in `docs/deviations.md`.

- [ ] **M-Ph2-6.7** — Mark FN-5 resolved in Floating Notes (TASKS_PH2.md footer table).

- [ ] **M-Ph2-6.8** — Write tests:
  - Instance registration file written on startup; deleted on clean shutdown.
  - Stale heartbeat detected after `STALE_LOCK_TTL` seconds.
  - Heal removes the stale file and logs at WARNING.

**Acceptance check**:
- [ ] Instance registration file written on startup; deleted on clean shutdown
- [ ] `detect_stale_locks()` correctly identifies stale entries by `last_heartbeat` age
- [ ] Startup step 5 activates heal dialog when `ENABLE_STALE_LOCK_CHECK=true`
- [ ] `INTENTIONALLY SKIPPED` path preserved when `ENABLE_STALE_LOCK_CHECK=false`
- [ ] `STALE_LOCK_TTL` constant in `src/config/defaults.py`
- [ ] DEV-004 marked `resolved` in `docs/deviations.md`

---

## M-Ph2-7 — Test Docstrings and Coverage Sweep

**Feature branch**: `feature/test-docstrings-coverage`  
**Dependency**: M-Ph2-0. **Can run in parallel with any other sub-phase.**  
**Resolves**: §12 Ph2 gate criterion "Google-style docstrings on test modules and
test functions"

> Ph1 explicitly exempted test modules and test functions from the docstring gate
> criterion. Ph2 removes this exemption: all test modules and test functions must have
> Google-style docstrings before the Ph2 gate.

- [x] **M-Ph2-7.1** — Audit all test files under `tests/` (or equivalent):
  - List every test module missing a module-level docstring.
  - List every `test_*` function missing a one-line docstring.
  - Log the counts; commit this audit note to the branch PR description.

- [x] **M-Ph2-7.2** — Add Google-style module docstrings to all test modules:
  ```python
  """Tests for <module under test>.

  Covers: <brief scope statement — one sentence>.
  """
  ```

- [x] **M-Ph2-7.3** — Add one-line Google-style docstrings to all `test_*` functions:
  ```python
  def test_mask_engine_rejects_out_of_range():
      """Verify MaskEngine raises hard block when value exceeds range_check rule."""
  ```

- [x] **M-Ph2-7.4** — Run full coverage sweep:
  ```
  python -m pytest --cov=src --cov-branch --cov-report=term-missing
  ```
  Identify any module below 80% branch coverage. For each gap: add tests (preferred)
  or document a justified exemption in `pytest.ini` (with an inline comment: never
  silent omissions).

- [x] **M-Ph2-7.5** — Run the full static analysis suite and confirm no new violations:
  ```
  python run_static_analysis.py
  ```

**Acceptance check**:
- [x] Every test module has a module-level Google-style docstring
- [x] Every `test_*` function has a one-line Google-style docstring
- [x] `python -m pytest --cov=src --cov-branch` reports ≥ 80% branch coverage (entire
  codebase)
- [x] Static analysis suite passes without new violations

---

## M-Ph2-8 — Ph2 Gate Verification and Version Bump

**Feature branch**: `feature/ph2-gate`  
**Dependency**: All of M-Ph2-0 through M-Ph2-7 must be complete.  
**This is the final gate step.**

- [ ] **M-Ph2-8.1** — Define and commit performance benchmarks to `docs/OPEN_ITEMS.md`
  (**§12 mandatory gate criterion — Ph3 cannot proceed without these being defined**).
  Measure on the reference machine and commit the following values under a new section:
  "Performance Benchmarks — Defined at Ph2 Gate (§12)":
  - **Startup time**: cold start — from `docker compose up` to first interactive frame
    rendered (in milliseconds).
  - **File-open latency**: time from user click to first editable cell rendered, for a
    reference workbook (document the reference workbook: sheet count, row count, column
    count, file size in bytes).
  - **Maximum tested file size**: largest `.xlsx` workbook opened without error or OOM;
    report properties: sheet count, row count, column count, file size in bytes.

- [ ] **M-Ph2-8.2** — Implement Dockerfile build checksum validation (Q7.4 — deferred
  from Ph1):
  - Activate the placeholder `ARG SRC_ARCHIVE_SHA256` and commented-out validation
    `RUN` block in `Dockerfile` (included at Ph0, see M0-6.1).
  - Scope: base image digest + `requirements.txt` hash + source archive hash.
  - Document the checksum computation in `Dockerfile` inline comments.

- [ ] **M-Ph2-8.3** — Configure Trivy CVE scanning (FN-7 — "must be before Beta"):
  - Add Trivy as a step in `run_static_analysis.py` (or a `Makefile` target).
  - Run against the built Docker image: `trivy image projectbudgetinator-1-app`.
  - Establish a baseline: CRITICAL and HIGH severity CVEs must be zero at the Ph2 gate.
  - Document the clean scan result under a new section in `docs/OPEN_ITEMS.md`:
    "Security — CVE Scan Baseline (Ph2 gate)".
  - Mark FN-7 resolved in Floating Notes.

- [ ] **M-Ph2-8.4** — Re-verify all Ph2 gate criteria in `docs/OPEN_ITEMS.md`:

  | Criterion | Status |
  |---|---|
  | `docs/mysql_transition_strategy.md` is first Ph2 commit | ✅ / ❌ |
  | All mask rules exercised by tests | ✅ / ❌ |
  | Schema-strict rejection + mismatch export tested | ✅ / ❌ |
  | Plausibility rules active + tested | ✅ / ❌ |
  | MySQL schema migrated and tested | ✅ / ❌ |
  | Full Argon2id auth + admin/dev permissions defined | ✅ / ❌ |
  | Stale-lock detection and healing active | ✅ / ❌ |
  | Google-style docstrings on test modules/functions | ✅ / ❌ |
  | Coverage ≥ 80% (entire codebase) | ✅ / ❌ |
  | Performance benchmarks committed to `docs/OPEN_ITEMS.md` | ✅ / ❌ |
  | Dockerfile build checksum implemented | ✅ / ❌ |
  | Trivy CVE scan: 0 CRITICAL/HIGH; scan result committed | ✅ / ❌ |

- [ ] **M-Ph2-8.5** — Run the full static analysis suite one final time:
  ```
  python run_static_analysis.py
  ```
  All tools must complete without new violations (pre-existing baseline failures are
  acceptable; new regressions are not).

- [ ] **M-Ph2-8.6** — Run `bumpver update` to advance the version to `v0.1.0-beta.1`:
  ```
  python -m bumpver update --tag beta --tag-num 1
  ```
  Confirm `src/version.py` `__version__ = "0.1.0-beta.1"` and `pyproject.toml`
  `version = "0.1.0-beta.1"`.

- [ ] **M-Ph2-8.7** — Merge `feature/ph2-gate` to `develop`. Then merge `develop` to
  `master` and apply the version tag:
  ```
  git checkout master
  git merge develop
  git tag v0.1.0-beta.1
  git push origin master --tags
  ```

**Acceptance check**:
- [ ] All 12 gate criteria in M-Ph2-8.4 confirmed ✅
- [ ] `src/version.py` `__version__ = "0.1.0-beta.1"`
- [ ] `pyproject.toml` `version = "0.1.0-beta.1"`
- [ ] Tag `v0.1.0-beta.1` applied to `master`
- [ ] Static analysis clean run; no new regressions

---

## Floating Notes

| ID | Note | Date | Status |
|----|------|------|--------|
| FN-Ph2-1 | MySQL credentials: never hardcode; use `.env` (dev) or Docker secrets (production). `.env` must be in `.gitignore` | 2026-03-25 | Open |
| FN-Ph2-2 | Python MySQL driver final selection made in M-Ph2-4.1. Constitution §4 must be updated before driver is added to `requirements.txt` | 2026-03-25 | Open |
| FN-Ph2-3 | `docs/IMPLEMENTATION_PLAN_PH2.md` — high-level Ph2 design document — may be created alongside `docs/mysql_transition_strategy.md` in M-Ph2-0; not a gate blocker | 2026-03-25 | **Resolved 2026-03-25** — `docs/IMPLEMENTATION_PLAN_PH2.md` created |
| FN-Ph2-4 | FN-5 (heartbeat) from TASKS_PH1 — resolved in M-Ph2-6.1 | 2026-03-25 | Open |
| FN-Ph2-5 | FN-6 (`registered_email` admin flow) from TASKS_PH1 — resolved in M-Ph2-5.4 | 2026-03-25 | Open |
| FN-Ph2-6 | FN-7 (Trivy CVE scanning) from TASKS_PH1 — resolved in M-Ph2-8.3 | 2026-03-25 | Open |
| FN-Ph2-7 | TASKS_PH2.md task items currently show `[ ]` — mark `[x]` as milestones complete; do not retroactively edit task descriptions | 2026-03-25 | Open |

---

*Last updated: 2026-03-25 (Ph1 gate passed; Ph2 sub-phase breakdown defined; Ph2 work begins on `develop` branch)*  
*Governed by: `docs/CONSTITUTION.md` v0.1.0-alpha.2*  
*Source plan: `docs/IMPLEMENTATION_PLAN_PH2.md`*  
*Cross-referenced: `docs/deviations.md` (DEV-004, DEV-012, DEV-015), `docs/OPEN_ITEMS.md` ("Ph2 Sub-Phase Breakdown", "Ph2 gate criteria")*

### OPEN_ITEMS Resolution Mapping

The table below maps each open item in `docs/OPEN_ITEMS.md` that must be resolved
**at or before the Ph2 gate** to the TASKS_PH2 milestone that resolves it.

| OPEN_ITEMS entry | Resolving milestone | Ph2 gate blocker? |
|---|---|---|
| Ph2 Sub-Phase Breakdown (§12) | M-Ph2-0 | Yes — prerequisite |
| JSON→MySQL Transition Strategy (§12) | M-Ph2-0.1 | Yes — first Ph2 commit |
| Schema-strict file rejection (§2.2b) | M-Ph2-1 | Yes |
| Mismatch report export tested | M-Ph2-1.5 | Yes |
| Mask engine activation (§12) | M-Ph2-2 | Yes |
| Plausibility rules (§12) | M-Ph2-3 | Yes |
| MySQL 8.4.3 introduction + driver selection (§4, §12) | M-Ph2-4 | Yes |
| Auth & User Identification — Argon2id full impl (Q5.4) | M-Ph2-5.1 | Yes |
| Admin vs Dev Account Permissions | M-Ph2-5.3 | Yes |
| `registered_email` in-app admin flow (FN-6) | M-Ph2-5.4 | Yes |
| Heartbeat mechanism (FN-5) | M-Ph2-6.1 | Yes — DEV-004 prerequisite |
| Stale-lock detection — DEV-004 | M-Ph2-6 | Yes |
| Google-style docstrings on test modules/functions (§6.4) | M-Ph2-7 | Yes |
| Coverage ≥ 80% entire codebase | M-Ph2-7.4 | Yes |
| Performance Benchmarks (§12) | M-Ph2-8.1 | Yes — mandatory |
| Dockerfile Build Checksum (Q7.4) | M-Ph2-8.2 | Yes |
| CVE Scanning Tool — Trivy (FN-7) | M-Ph2-8.3 | Yes — pre-Beta |
| Template Rules — Who Creates Them? (Q3.2) | Not a Ph2 gate blocker | No — Ph2+ |
| Template Packaging (Q7.4 / Q7.5) | Not a Ph2 gate blocker | No — Ph2/Ph3 |
| GDPR Checklist Document (§12) | Not a Ph2 deliverable | No — Ph3 gate |
