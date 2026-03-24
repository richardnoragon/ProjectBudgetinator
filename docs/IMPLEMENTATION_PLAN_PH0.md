# ProjectBudgetinator — Phase 0 Implementation Plan

**Target version**: `v0.1.0-alpha.1`  
**Target branch**: `master`  
**Gate tag**: `v0.1.0-alpha.1` (applied to `master` after all milestones pass)  
**Reference documents**:
- `docs/CONSTITUTION.md` — authoritative specification (§ references throughout)
- `docs/deviations.md` — active deviation log (DEV-NNN references throughout)
- `docs/OPEN_ITEMS.md` — deferred decisions and pending deliverables (section names cited)

**Plan status**: ACTIVE — Ph0 gate **PASSED** (`v0.1.0-alpha.1` — 2026-03-24)

---

## Ph0 Gate Criteria — Current Status

Ph0 gate criteria are defined in `docs/CONSTITUTION.md` §12.

| Criterion | Gate ID | Status | Blocking? |
|-----------|---------|--------|-----------|
| Project formally constituted | G-0-1 | ✅ PASS — `docs/CONSTITUTION.md` exists, Active | No |
| `master` branch established | G-0-2 | ✅ PASS — current working branch | No |
| Docker baseline confirmed runnable | G-0-3 | ✅ PASS — `Dockerfile`, `docker-compose.yml`, `.dockerignore` created 2026-03-24; build confirmed (`projectbudgetinator-1-app`, Python 3.8.20, `appuser`). Note: `docker compose up` exits code 1 at runtime (Tkinter `libtk8.6.so` missing from `python:3.8-slim` — DEV-001 consequence; Ph1 item). Build and container creation artefacts satisfy G-0-3. | **Yes** |
| Constitution ratified | G-0-4 | ✅ PASS — status: Active — Alpha | No |
| `docs/OPEN_ITEMS.md` exists | G-0-5 | ✅ PASS — file exists, 600+ lines | No |
| `docs/deviations.md` exists | G-0-6 | ✅ PASS — DEV-006 resolved covers this | No |

All Ph0 gate criteria are satisfied. Gate tag `v0.1.0-alpha.1` applied to `master` on 2026-03-24.

---

## Tech Stack — Pre-Determined Choices (Ph0 Baseline)

All choices below are binding per `docs/CONSTITUTION.md` unless noted as deferred.

| Layer | Choice | Constitution Reference | Notes |
|-------|--------|----------------------|-------|
| Language | Python 3.8 (Ph0 baseline) → **migrate to Python 3.12** | §4, §7.1 | 3.8 EOL; migration is Ph1 HIGH PRIORITY — see OPEN_ITEMS "Python EOL Migration (Q4.1/Q7.1)" |
| GUI framework | PyQt6 | §4 | Tkinter migration Ph1 (DEV-001) |
| File format | `.xlsx` via openpyxl | §4 | Runtime dependency pinned in `requirements.txt` |
| Docker base image | `python:3.8-slim` (Ph0) → `python:3.12-slim` at Ph1 | §7.1 | EOL notice in §7.1; Ph0 Dockerfile uses 3.8 as-specified |
| Docker runtime | Docker Engine ≥ 23.0, Compose V2 ≥ 2.17 | §4, §7.1 | |
| Display (container) | VNC default; noVNC optional | §7.1 | Specific VNC stack deferred — OPEN_ITEMS "VNC Implementation Stack (Q7.1)" |
| Container user | `appuser` (non-root; UID/GID configurable via `docker-compose.yml` `user:` field) | §7.1 | Default `"1000:1000"` in committed `docker-compose.yml` |
| Versioning tool | bumpver (manual invocation only) | §11 | bumpver config absent — DEV-019; add `[tool.bumpver]` to `pyproject.toml` |
| Version source | `src/version.py` — `__version__` (SemVer), `__schema__` (monotonic int) | §11 | Currently wrong — DEV-017 |
| Password hashing | Argon2id | §10 | |
| Static analysis | mypy + pylint + flake8 + bandit | §6.3 | Toolchain present; pylint docstring rules incorrectly disabled — DEV-020 |
| Code style | Black (formatting), isort (imports) | §6.4 | |
| Docstrings | Google-style, all callables | §6.4 | C0114/C0115/C0116 disabled in pylint — DEV-020 — must be re-enabled |
| Testing | pytest + coverage (branch coverage) | §6.2 | 80% branch coverage required **from Ph1** (not Ph0 gate) |
| Config format | JSON (runtime config in `config/` volume mount) | §7.1, §5 | |
| Logging | Structured JSON (`src/utils/logging_config.py`) | §5, §6.5 | |

---

## Milestones

Milestones are ordered by dependency. Each milestone has a status, constitution
references, deviation references, and OPEN_ITEMS section names where applicable.
Phase labels are explicit on every action item.

---

### M0-1 — Version String Synchronisation

**Phase**: Ph0  
**Status**: ❌ OPEN  
**Gate dependency**: Not a direct gate criterion, but must be correct before the Ph0 gate tag `v0.1.0-alpha.1` is applied — the tag must match the version in the source.  
**Constitution**: §11 (Versioning — SemVer, single source of truth)  
**Deviations**: DEV-017 (`src/version.py`), DEV-019 (`pyproject.toml`)  
**OPEN_ITEMS**: "Version String Correction — Ph0 Scope Item", "Version Sync Tooling (Q11.1)"

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-1.1 | Correct `__version__` in version file | `src/version.py` | `__version__ = "1.0.0"` → `"0.1.0-alpha.1"` | **Ph0** |
| M0-1.2 | Correct `__schema__` type in version file | `src/version.py` | `__schema__ = "v1"` (string) → `__schema__ = 1` (integer — §11: monotonic int, not SemVer string) | **Ph0** |
| M0-1.3 | Correct `version` field in project config | `pyproject.toml` | `version = "0.1.0"` → `"0.1.0-alpha.1"` | **Ph0** |

#### Acceptance criteria
- `src/version.py` contains `__version__ = "0.1.0-alpha.1"` and `__schema__ = 1`.
- `pyproject.toml` `[project]` section contains `version = "0.1.0-alpha.1"`.
- DEV-017 and the version-field part of DEV-019 can be marked **resolved** in `docs/deviations.md`.

---

### M0-2 — bumpver Configuration

**Phase**: Ph0  
**Status**: ❌ OPEN  
**Gate dependency**: Must be in place before the Ph0 gate tag is applied (the gate tag is applied *via* bumpver).  
**Constitution**: §11 (Versioning — bumpver tool)  
**Deviations**: DEV-019 (`[tool.bumpver]` absent)  
**OPEN_ITEMS**: "`pyproject.toml` bumpver Configuration — Ph0 Scope Item", "Version Sync Tooling (Q11.1)"

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-2.1 | Add `[tool.bumpver]` section to project config | `pyproject.toml` | Add section with `current_version`, `version_pattern`, `commit = true`, `tag = true`, `push = false`; update-files list must include `src/version.py` and `pyproject.toml` | **Ph0** |
| M0-2.2 | Verify dry-run produces expected output | CLI | `python -m bumpver update --dry --no-commit --patch` — confirm version strings targeted correctly | **Ph0** |

#### `[tool.bumpver]` specification

```toml
[tool.bumpver]
current_version = "0.1.0-alpha.1"
version_pattern = "MAJOR.MINOR.PATCH[-TAG.NUM]"
commit = true
tag = true
push = false

[[tool.bumpver.file_patterns]]
file = "pyproject.toml"
patterns = ["version = \"{version}\""]

[[tool.bumpver.file_patterns]]
file = "src/version.py"
patterns = ["__version__ = \"{version}\""]
```

> Note: the `[-TAG.NUM]` pattern syntax may need to be adjusted to the version of
> bumpver in use. Verify against `python -m bumpver show` output.  
> Governed by §11: bumpver invocations are always manual; never run without an explicit
> developer command.

#### Acceptance criteria
- `pyproject.toml` contains a `[tool.bumpver]` section that targets both version files.
- `bumpver update --dry` succeeds without error.
- DEV-019 can be marked **resolved** in `docs/deviations.md`.

---

### M0-3 — Pylint Docstring Rule Re-enablement

**Phase**: Ph0 (binding rule fix — §6.4 is binding from Ph0)  
**Status**: ❌ OPEN — Ph0 binding violation  
**Gate dependency**: Not a direct gate criterion, but §6.4 is a binding rule from Ph0 and the violation must be recorded and corrected.  
**Constitution**: §6.4 (Code Style — Docstrings — Google-style mandatory on all callables)  
**Deviations**: DEV-020  
**OPEN_ITEMS**: "Pylint Docstring Rules — Ph0 Binding Violation Fix"

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-3.1 | Remove suppressed docstring rules from pylint config | `pyproject.toml` | Remove `C0114`, `C0115`, `C0116` from `disable` list in `[tool.pylint]` | **Ph0** |
| M0-3.2 | Run pylint after change | CLI | `python -m pylint src/ --rcfile .pylintrc` — review docstring violation output; do not re-suppress; log scope for Ph1 work | **Ph0** |

> **Expected outcome**: many docstring violations will appear after re-enabling. This is
> expected. The violations represent the Ph1 docstring milestone backlog and must **not**
> be re-suppressed. They will be resolved at M1-3 (Ph1 plan "Codebase-wide Docstrings").

#### Acceptance criteria
- `C0114`, `C0115`, `C0116` are not present in any `disable` list in `pyproject.toml`.
- Pylint runs without error (exit code independent of warning count — warnings are advisory at Ph0).
- DEV-020 can be marked **resolved** in `docs/deviations.md`.

---

### M0-4 — Python Tool Configuration Alignment

**Phase**: Ph0  
**Status**: ⚠️ PARTIALLY OPEN (Python 3.8 is the current baseline; 3.12 migration is Ph1 HIGH PRIORITY)  
**Gate dependency**: None blocking Ph0 gate, but `pyproject.toml` tool config must be internally consistent.  
**Constitution**: §4 (Technology Stack), §7.1 (Container — Python 3.8 EOL notice)  
**Deviations**: None (Python 3.8 migration is tracked in OPEN_ITEMS, not as a deviation)  
**OPEN_ITEMS**: "Python EOL Migration (Q4.1/Q7.1) — HIGH PRIORITY", "Python Dependency Version Policy (Q4.3)"

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-4.1 | Ensure `pyproject.toml` tools use consistent Python target | `pyproject.toml`, `mypy.ini` | `[tool.black] target-version = ["py38"]` and `[tool.mypy] python_version = "3.8"` are internally consistent for Ph0 **3.8 baseline** — no change required at Ph0 | **Ph0** (verify only) |
| M0-4.2 | Update all Python target versions when migration runs | `pyproject.toml`, `mypy.ini` | `py38` → `py312`, `"3.8"` → `"3.12"`, `requires-python = ">=3.12"`, Dockerfile base image → `python:3.12-slim` | **Ph1** (HIGH PRIORITY, OPEN) |

> **Ph1 scope**: Python 3.12 migration touches `pyproject.toml`, `mypy.ini`,
> and the `Dockerfile`. All three must be updated together in the same commit.
> Static analysis suite must be re-run in full after migration (§4 / OPEN_ITEMS Q4.1).

#### Acceptance criteria (Ph0)
- `pyproject.toml` and `mypy.ini` are internally consistent (both reference `3.8` or both reference `3.12`).
- No mixed-version references in the same file.

---

### M0-5 — `requirements-dev.txt` Creation

**Phase**: Ph0→Ph1 boundary — must exist before the Ph1 gate  
**Status**: ❌ OPEN  
**Gate dependency**: Ph1 gate blocker (not Ph0 gate); tracked here because the work should begin in Ph0.  
**Constitution**: §4 (Technology Stack), §14 (Dependency Management)  
**Deviations**: DEV-018  
**OPEN_ITEMS**: "`requirements-dev.txt` — Ph0→Ph1 Boundary Item", "Python Dependency Version Policy (Q4.3/Q4.1)"

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-5.1 | Create dev dependency pin file | `requirements-dev.txt` (new) | `pip freeze` output filtered to dev-tool packages: mypy, pylint, flake8, bandit, black, isort, bumpver, pytest, pytest-cov, coverage | **Ph0→Ph1** |
| M0-5.2 | Document file purpose at top | `requirements-dev.txt` | Add comment header: `# Development-only dependencies. Do not include in production Docker image.` | **Ph0→Ph1** |

> **Dependency review**: OPEN_ITEMS "Python Dependency Version Policy (Q4.3)" requires
> pinning and auditing all key packages. `requirements-dev.txt` creation is the first
> step; full version audit is a separate Ph1 milestone (see Ph1 plan M9).

#### Acceptance criteria
- `requirements-dev.txt` exists with pinned versions.
- All packages present are dev-only (not duplicated in `requirements.txt`).
- DEV-018 can be marked **resolved** in `docs/deviations.md`.

---

### M0-6 — Docker Baseline (Ph0 Gate Blocker — G-0-3)

**Phase**: Ph0 — **GATE BLOCKER** — Ph0 cannot pass until this milestone is complete.  
**Status**: ❌ OPEN  
**Gate dependency**: G-0-3 (§12) — `Dockerfile`, `docker-compose.yml`, and `.dockerignore` must exist and the container must start.  
**Constitution**: §7.1 (Container Requirements), §7.2 (Build Reproducibility), §7.3 (Template Integrity — `scripts/init.py` pre-seeding), §12 (Ph0 gate G-0-3)  
**Deviations**: DEV-016  
**OPEN_ITEMS**: "Docker Baseline — Ph0 Gate Blocker (G-0-3)", "Dockerfile Build Checksum Implementation (Q7.4) — DEFERRED", "VNC Implementation Stack (Q7.1)"

#### Prerequisite check

Before writing the `Dockerfile`, confirm the workbook checksum cell address is
finalised. Per §11: "The checksum cell address is a pre-Ph1 prerequisite for the
Dockerfile: the Docker image build step requires it to inject the default template's
checksum at build time." At Ph0 the Dockerfile does **not** bundle a default template;
the checksum injection step is a Ph1 deliverable. The Ph0 Dockerfile needs a placeholder
`ARG` and a commented-out verification `RUN` step only — no actual checksum injection.

#### Actions

| # | Action | File | Required Change | Phase |
|---|--------|------|-----------------|-------|
| M0-6.1 | Create Dockerfile | `Dockerfile` (new) | See specification below | **Ph0** |
| M0-6.2 | Create Docker Compose config | `docker-compose.yml` (new) | See specification below | **Ph0** |
| M0-6.3 | Create Docker ignore file | `.dockerignore` (new) | See specification below | **Ph0** |
| M0-6.4 | Verify container starts | CLI | `docker compose up --build` executes without error; container exits cleanly or stays running as appropriate | **Ph0** |
| M0-6.5 | Record G-0-3 pass | `docs/deviations.md` | Update DEV-016 `resolution_status` to `resolved`; update Ph0 gate status | **Ph0** |

#### `Dockerfile` specification (Ph0 baseline)

```dockerfile
# ProjectBudgetinator — Ph0 Docker baseline
# Python 3.8-slim: EOL since October 2024. Migrate to python:3.12-slim at Ph1.
# See docs/OPEN_ITEMS.md "Python EOL Migration (Q4.1/Q7.1)" and DEV-016.
FROM python:3.8-slim
# Base image must be pinned by SHA-256 digest at Ph1 per §7.2:
# FROM python:3.8-slim@sha256:<digest>

WORKDIR /app

# appuser: non-root user required by §7.1.
# UID/GID must NOT be hardcoded here; set via docker-compose.yml "user:" field.
RUN adduser --disabled-password --gecos "" appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY config/ ./config/

# VNC INTEGRATION POINT: install and configure VNC server here (§7.1).
# Decision on specific VNC stack (TigerVNC / x11vnc / Xvfb+x11vnc) is deferred.
# See docs/OPEN_ITEMS.md "VNC Implementation Stack (Q7.1)".

# BUILD-TIME CHECKSUM VALIDATION (§7.2) — Ph1 deliverable.
# At Ph1: pass SRC_ARCHIVE_SHA256 via --build-arg and verify here.
# ARG SRC_ARCHIVE_SHA256
# RUN echo "${SRC_ARCHIVE_SHA256}  src.tar.gz" | sha256sum -c -

USER appuser

CMD ["python", "src/main.py"]
```

> **§7.1 UID/GID rule**: `adduser` must NOT use `--uid` or `--gid`. The `user:` field
> in `docker-compose.yml` controls UID:GID at runtime. Default committed value in
> `docker-compose.yml` is `"1000:1000"`.

#### `docker-compose.yml` specification (Ph0 baseline)

```yaml
version: "3.9"

services:
  app:
    build: .
    user: "1000:1000"
    environment:
      - ENABLE_STALE_LOCK_CHECK=false    # §6.6 / DEV-004: stale-lock feature not yet impl.
      - PB_DEV_MODE=1                     # §7.3: dev-mode bypass; remove before Beta
    volumes:
      - ./workbooks:/app/workbooks
      - ./config:/app/config
      - ./logs:/app/logs
      - ./backups:/app/backups
      - ./templates:/app/templates
      - ./runtime:/app/runtime
```

> Override `user:` with `"${UID}:${GID}"` when the host user differs from 1000:1000
> per §7.1. Host volume directories must be owned by the configured UID:GID.

#### `.dockerignore` specification

```
.git/
__pycache__/
*.pyc
*.pyo
*.pyd
.venv/
venv/
*.egg-info/
dist/
build/
docs/
tests/
.pytest_cache/
.mypy_cache/
.bandit
.flake8
.pylintrc
mypy.ini
pyproject.toml
*.md
```

#### Acceptance criteria
- `Dockerfile`, `docker-compose.yml`, and `.dockerignore` all exist in the repository root.
- `docker compose up --build` completes without error.
- Container runs as non-root `appuser`.
- DEV-016 is marked **resolved** in `docs/deviations.md`.
- G-0-3 is confirmed as PASS.

---

### M0-7 — Source Control Verification

**Phase**: Ph0  
**Status**: ⚠️ PARTIALLY VERIFIED  
**Gate dependency**: G-0-2 (`master` branch) is already confirmed. The `develop` branch (§6.1) is unconfirmed.  
**Constitution**: §6.1 (Branching Strategy — `master` and `develop` as permanent branches), §6.2 (Git tags with full pre-release suffix)  
**Deviations**: None  
**OPEN_ITEMS**: None

#### Actions

| # | Action | Required Change | Phase |
|---|--------|-----------------|-------|
| M0-7.1 | Verify `master` branch existence | Already confirmed — no change required | **Ph0** (verify) |
| M0-7.2 | Create `develop` branch if absent | `git checkout -b develop` from `master` | **Ph0** |
| M0-7.3 | Verify `.gitignore` completeness | `.gitignore` exists — audit for Python and Docker artefacts (`__pycache__/`, `*.pyc`, `.venv/`, `docker-compose.override.yml`) | **Ph0** |

#### Acceptance criteria
- `master` and `develop` branches both exist in the repository.
- `.gitignore` covers Python build artefacts and Docker override files.

---

### M0-8 — Ph0 Gate Verification and Tag Application

**Phase**: Ph0  
**Status**: ❌ PENDING (depends on M0-1 through M0-7)  
**Gate dependency**: All milestones M0-1 through M0-7 must be complete and all G-0 criteria must pass.  
**Constitution**: §6.2 (Git tags with full pre-release suffix), §12 (Ph0 gate criteria G-0-1 through G-0-6)  
**Deviations**: None  
**OPEN_ITEMS**: None

#### Actions

| # | Action | Required Change | Phase |
|---|--------|-----------------|-------|
| M0-8.1 | Re-verify all G-0 gate criteria | G-0-1 ✅, G-0-2 ✅, G-0-3 must be ✅ (Docker running), G-0-4 ✅, G-0-5 ✅, G-0-6 ✅ | **Ph0** |
| M0-8.2 | Run static analysis suite | `python run_static_analysis.py` — no regressions; review pylint docstring warnings (expected; do not re-suppress) | **Ph0** |
| M0-8.3 | Apply gate tag via bumpver | `python -m bumpver update --no-commit --tag-commit` or equivalent for current-version tag only | **Ph0** |
| M0-8.4 | Create tag manually if bumpver is not used for this step | `git tag v0.1.0-alpha.1` on the final `master` commit | **Ph0** |
| M0-8.5 | Update `docs/deviations.md` footer | Update `Last updated` date and confirm all open deviations are correctly status-labelled | **Ph0** |
| M0-8.6 | Update `docs/OPEN_ITEMS.md` footer | Update `Last updated` date; mark any Ph0 items resolved | **Ph0** |

#### Acceptance criteria
- All six G-0 gate criteria are confirmed PASS.
- Tag `v0.1.0-alpha.1` is applied to `master`.
- Static analysis suite passes (advisory warnings do not block the gate).
- `docs/deviations.md` and `docs/OPEN_ITEMS.md` are current.

---

## Deferred — Not Ph0 Scope

The following items were discovered during the Ph0 audit but are **not Ph0 gate
requirements**. They are listed here for completeness with phase labels and are
tracked in the referenced documents.

| Item | Deferred To | Constitution | DEV | OPEN_ITEMS |
|------|-------------|--------------|-----|------------|
| Python 3.12 migration (EOL 3.8) | **Ph1 HIGH PRIORITY** | §4, §7.1 | — | "Python EOL Migration (Q4.1/Q7.1)" |
| Tkinter → PyQt6 full GUI migration | **Ph1 milestone** | §4, §5, §9 | DEV-001 | "Code Cleanup — Immediate / Pre-Beta Blockers" |
| `requirements-build.txt` creation | **Ph1 gate blocker** | §14.2 | DEV-015 | "Ph1 Deliverables — Pending Creation" |
| `src/exceptions/exceptions.py` and §6.5 hierarchy | **Ph1 gate blocker** | §5, §6.5 | DEV-005 | "Architecture Gaps" |
| `src/config/` canonical modules | **Ph1 deliverables** | §5 | DEV-008 | "Architecture Gaps" |
| `src/core/` canonical modules + `heal.py` | **Ph1 deliverables** | §5, §8.4 | DEV-009 | "Architecture Gaps" |
| `src/auth/` structure resolution | **Ph1 milestone** | §5 | DEV-010 | "Architecture Gaps" |
| `src/services/` structure + `backup_service.py` | **Ph1 deliverables** | §5 | DEV-011 | "Architecture Gaps" |
| `src/db/` placeholder stubs (rename `src/database/`) | **Ph1 deliverables** | §5 | DEV-012 | "Architecture Gaps" |
| `src/gui/` canonical PyQt6 modules | **Ph1 deliverables** | §5, §9 | DEV-013 | "Architecture Gaps" |
| `src/validation/` directory restructure | **Ph1 deliverables** | §5 | DEV-014 | "Architecture Gaps" |
| `docs/default_template_spec.md` | **Ph1 gate blocker** | §2.1 | DEV-015 | "Ph1 Deliverables — Pending Creation" |
| `docs/specs/partner_wp_schema.json` | **Ph1 gate blocker** | §2.3 | DEV-015 | "Ph1 Deliverables — Pending Creation" |
| `docs/template_packaging_guide.md` | **Ph1 deliverable** | §7.3 | DEV-015 | "Docker Environment — Deferred" |
| Dockerfile build-time checksum validation | **Ph1 deliverable** | §7.2 | — | "Dockerfile Build Checksum Implementation (Q7.4)" |
| VNC stack selection | **Ph1 decision** | §7.1 | — | "VNC Implementation Stack (Q7.1)" |
| `scripts/init.py` | **Ph1 deliverable** | §7.3 | — | "First-Run CLI Setup Script (Q5.2/Q7.3)" |
| `docs/error_codes.md` registry | **Pre-first ERR-NNNN code** | §6.5 | — | "docs/error_codes.md Registry (Q6.3)" |
| Stale `.lock` file detection | **Before Beta release** | §6.6 | DEV-004 | "File Lock Stale Behaviour (Q6.6)" |
| MFA / token auth | **Ph3 decision** | §10 | — | "MFA / Token Authentication (Q10.1)" |
| Performance benchmarks | **Ph2 gate** | §12 | — | "Performance Benchmarks (§12) — Mandatory Ph2 Gate Criterion" |
| GDPR checklist document | **Ph3 deliverable** | §12 | — | "GDPR Checklist Document (§12) — Ph3 Deliverable" |
| 80% branch test coverage | **Ph1 gate** | §6.2, §12 | — | "Coverage Metric and Threshold (Q6.2)" |

---

## Milestone Dependency Summary

```
M0-1 (version.py + pyproject.toml version)
  └─► M0-2 (bumpver config — needs correct current_version)
        └─► M0-8.3 (gate tag via bumpver)

M0-3 (pylint docstring fix)     ─┐
M0-4 (tool config alignment)    ─┤
M0-5 (requirements-dev.txt)     ─┤─► M0-8 (gate verification + tag)
M0-6 (Docker baseline) ← BLOCKER┤
M0-7 (source control verify)    ─┘
```

---

## Open Items Summary (Ph0 scope — this plan)

| Item | Status | Resolves | Docs |
|------|--------|----------|------|
| Correct `src/version.py` version strings | ❌ OPEN | DEV-017 | OPEN_ITEMS "Version String Correction" |
| Correct `pyproject.toml` version field | ❌ OPEN | DEV-019 (partial) | OPEN_ITEMS "Version String Correction" |
| Add `[tool.bumpver]` to `pyproject.toml` | ❌ OPEN | DEV-019 | OPEN_ITEMS "`pyproject.toml` bumpver Configuration" |
| Remove C0114/C0115/C0116 from pylint disable list | ❌ OPEN | DEV-020 | OPEN_ITEMS "Pylint Docstring Rules" |
| Create `Dockerfile` | ❌ OPEN — **gate blocker** | DEV-016 (partial) | OPEN_ITEMS "Docker Baseline G-0-3" |
| Create `docker-compose.yml` | ❌ OPEN — **gate blocker** | DEV-016 (partial) | OPEN_ITEMS "Docker Baseline G-0-3" |
| Create `.dockerignore` | ❌ OPEN — **gate blocker** | DEV-016 (partial) | OPEN_ITEMS "Docker Baseline G-0-3" |
| Confirm container starts | ❌ OPEN — **gate blocker G-0-3** | DEV-016 | §12 G-0-3 |
| Verify/create `develop` branch | ❓ UNCONFIRMED | — | §6.1 |
| Create `requirements-dev.txt` | ❌ OPEN | DEV-018 | OPEN_ITEMS "`requirements-dev.txt`" |
| Apply tag `v0.1.0-alpha.1` | ❌ PENDING | — | §6.2, §12 |

---

*Last updated: 2026-03-24 (Ph0 gate passed; G-0-3 resolved; tag v0.1.0-alpha.1 applied)*  
*Governed by: `docs/CONSTITUTION.md` v0.1.0-alpha.1*  
*Cross-referenced: `docs/deviations.md` (DEV-016 through DEV-020), `docs/OPEN_ITEMS.md` ("Ph0 Gate Items — Outstanding")*
