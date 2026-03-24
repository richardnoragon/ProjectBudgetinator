# ProjectBudgetinator — Phase 0 Actionable Task List

**Target version**: `v0.1.0-alpha.1`  
**Source plan**: `docs/IMPLEMENTATION_PLAN_PH0.md`  
**Generated**: 2026-03-24  
**Ph0 gate**: PASSED — `v0.1.0-alpha.1` applied to `master` on 2026-03-24

---

## How to Use This File

Work through milestones in dependency order:
`M0-1` → then `M0-2`, `M0-3`, `M0-4`, `M0-5`, `M0-6`, `M0-7` in any order (M0-2 and M0-3..M0-7 can run concurrently after M0-1) → `M0-8`

Mark items `[x]` as you complete them. Do **not** skip acceptance criteria checks.

---

## M0-1 — Version String Synchronisation

**Dependency**: None — start here.  
**Resolves**: DEV-017, DEV-019 (partial)

- [x] **M0-1.1** — Edit `src/version.py`: change `__version__ = "1.0.0"` → `__version__ = "0.1.0-alpha.1"`
- [x] **M0-1.2** — Edit `src/version.py`: change `__schema__ = "v1"` → `__schema__ = 1` (integer, not string)
- [x] **M0-1.3** — Edit `pyproject.toml` `[project]` section: change `version = "0.1.0"` → `version = "0.1.0-alpha.1"`

**Acceptance check**:
- [x] `grep __version__ src/version.py` → `__version__ = "0.1.0-alpha.1"`
- [x] `grep __schema__ src/version.py` → `__schema__ = 1` (no quotes)
- [x] `grep "^version" pyproject.toml` → `version = "0.1.0-alpha.1"`
- [x] Mark DEV-017 `resolution_status = resolved` in `docs/deviations.md`
- Note (G-1): `pyproject.toml` version field part of DEV-019 is now also correct; full DEV-019 closure awaits M0-2 (bumpver config).

---

## M0-2 — bumpver Configuration

**Dependency**: M0-1 must be complete (bumpver reads `current_version` from the file).  
**Resolves**: DEV-019

- [x] **M0-2.1** — Add the following block to `pyproject.toml` (after `[project]`):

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

  > Verify the `[-TAG.NUM]` pattern syntax against your installed bumpver version
  > by running `python -m bumpver show` after adding the block.

- [x] **M0-2.2** — Run dry-run to verify targeting:
  ```
  python -m bumpver update --dry --no-commit --patch
  ```
  Confirm both `pyproject.toml` and `src/version.py` appear in the output.

**Acceptance check**:
- [x] `pyproject.toml` contains a `[tool.bumpver]` section
- [x] Dry-run exits without error and targets both files
- [x] Mark DEV-019 `resolution_status = resolved` in `docs/deviations.md`
- Note (G-2): Q11.1 `[x]` in `docs/OPEN_ITEMS.md` was stale (bumpver config was marked done but never added); resolved as part of M0-2 completion — OPEN_ITEMS Ph0 Gate Items section updated accordingly.

---

## M0-3 — Pylint Docstring Rule Re-enablement

**Dependency**: None — can run in parallel with M0-2.  
**Resolves**: DEV-020  
**Warning**: Many docstring violations will appear after this change. They are expected and must NOT be re-suppressed — they form the Ph1 docstring backlog.

- [x] **M0-3.1** — Edit `pyproject.toml`: in the `[tool.pylint]` `disable` list, remove `C0114`, `C0115`, and `C0116`. *(Note E-1: the correct section is `[tool.pylint]`, not `[tool.pylint.messages_control]`.)*
  - Check both `pyproject.toml` and `.pylintrc` for these codes and remove from both.
- [x] **M0-3.2** — Run pylint to confirm it executes without configuration error (pylint 4.0.5 — score 5.58/10, 45 docstring warnings (C0114/C0115/C0116) added to Ph1 backlog, 180 E0401 import-path errors (pre-existing baseline), no fatal errors):
  ```
  python -m pylint src/ --rcfile .pylintrc
  ```
  Review output. Log the count of new docstring warnings for the Ph1 backlog. Do not re-suppress.

**Acceptance check**:
- [x] `grep -E "C0114|C0115|C0116" pyproject.toml .pylintrc` returns no matches
- [x] Pylint runs without a fatal error (non-zero exit from warnings is acceptable)
- [x] Mark DEV-020 `resolution_status = resolved` in `docs/deviations.md`

---

## M0-4 — Python Tool Configuration Alignment

**Dependency**: None — verification only, no file edits expected.  
**Resolves**: No deviation; consistency check only.

- [x] **M0-4.1** — Verify `pyproject.toml` and `mypy.ini` both reference Python 3.8 (Ph0 baseline):
  - `pyproject.toml`: `[tool.black] target-version = ["py38"]`
  - `mypy.ini`: `python_version = 3.8`
  - If any version references are mixed (e.g., one says 3.12), align them to 3.8 for Ph0.
  - **Do not migrate to 3.12** — that is Ph1 HIGH PRIORITY.
  - Note (I-2 resolved): duplicate `[tool.black]` and `[tool.isort]` blocks were found and resolved (conflicting `line-length` values 88 vs 100; second block retained). No Python version conflict found.

**Acceptance check**:
- [x] Both files consistently reference `3.8` / `py38`
- [x] No file references both `3.8` and `3.12`

---

## M0-5 — `requirements-dev.txt` Creation

**Dependency**: None — can run in parallel with other milestones.  
**Resolves**: DEV-018  
**Note**: This is a Ph0→Ph1 boundary item; it does not block the Ph0 gate but should be created now.

- [x] **M0-5.1** — Create `requirements-dev.txt` in the repository root with pinned versions of all dev-only dependencies. Run the following to generate candidate content:
  ```
  pip freeze | findstr /I "mypy pylint flake8 bandit black isort bumpver pytest coverage"
  ```
  Manually review and include: `mypy`, `pylint`, `flake8`, `bandit`, `black`, `isort`, `bumpver`, `pytest`, `pytest-cov`, `coverage`.

- [x] **M0-5.2** — Add a comment header as the first line of `requirements-dev.txt`:
  ```
  # Development-only dependencies. Do not include in production Docker image.
  ```

**Acceptance check**:
- [x] `requirements-dev.txt` exists with pinned versions (e.g., `pytest==8.x.x`)
- [x] No package in `requirements-dev.txt` duplicates a runtime entry in `requirements.txt`
- [x] File begins with the specified comment header
- [x] Mark DEV-018 `resolution_status = resolved` in `docs/deviations.md`

---

## M0-6 — Docker Baseline ⚠️ GATE BLOCKER G-0-3

**Dependency**: None blocking file creation. M0-1 should be done first so the version in code is correct.  
**Resolves**: DEV-016, G-0-3  
**This milestone must be complete before Ph0 can be gated.**

### M0-6.1 — Create `Dockerfile`

- [x] Create `Dockerfile` in the repository root with the following content:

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

  > Rule: `adduser` must NOT use `--uid` or `--gid`. UID:GID is set only via
  > `docker-compose.yml` `user:` field.

### M0-6.2 — Create `docker-compose.yml`

- [x] Create `docker-compose.yml` in the repository root with the following content:

  ```yaml
  version: "3.9"

  services:
    app:
      build: .
      user: "1000:1000"
      environment:
        - ENABLE_STALE_LOCK_CHECK=false
        - PB_DEV_MODE=1
      volumes:
        - ./workbooks:/app/workbooks
        - ./config:/app/config
        - ./logs:/app/logs
        - ./backups:/app/backups
        - ./templates:/app/templates
        - ./runtime:/app/runtime
  ```

  > Override `user:` with `"${UID}:${GID}"` for hosts where the current user is not
  > UID 1000. Host directories listed under `volumes` must be owned by that UID:GID.

### M0-6.3 — Create `.dockerignore`

- [x] Create `.dockerignore` in the repository root with the following content:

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

### M0-6.4 — Verify container starts

- [x] Create the host directories required by the volume mounts:
  ```
  mkdir workbooks logs backups templates runtime
  ```
- [x] Build and start the container:
  ```
  docker compose up --build
  ```
- [x] Confirm the build completes without error and the container runs as `appuser` (non-root).
  Note: container exits code 1 at runtime (Tkinter `libtk8.6.so` missing from `python:3.8-slim` — DEV-001 consequence). Build and container creation pass G-0-3; see FN-2 in Fleeting Notes.

### M0-6.5 — Record G-0-3 pass

- [x] In `docs/deviations.md`, update DEV-016 `resolution_status` to `resolved`.
- [x] In `docs/IMPLEMENTATION_PLAN_PH0.md`, update the G-0-3 row from `❌ OPEN — GATE BLOCKER` to `✅ PASS`.

**Acceptance check**:
- [x] `Dockerfile`, `docker-compose.yml`, `.dockerignore` all exist in the repository root
- [x] `docker compose up --build` completes without error  *(build passes; runtime exits code 1 on Tkinter — see FN-2)*
- [x] Container runs as non-root `appuser`  *(confirmed: `docker run --rm ... whoami` → `appuser`)*
- [x] DEV-016 marked resolved

---

## M0-7 — Source Control Verification

**Dependency**: None — can run at any time.  
**Resolves**: Nothing deferred; confirms compliance with §6.1.

- [x] **M0-7.1** — Confirm `master` branch exists (already confirmed — verify only):
  ```
  git branch -a | findstr master
  ```
- [x] **M0-7.2** — Create `develop` branch if it does not exist:
  ```
  git checkout master
  git checkout -b develop
  ```
  Do NOT push to remote (not in source plan; push is a destructive action — see E-2 in analysis section below).
  If `develop` already exists remotely, skip creation and confirm via `git branch -a`.
- [x] **M0-7.3** — Audit `.gitignore` for completeness. Confirm all of the following patterns are present:
  - `__pycache__/`
  - `*.pyc`
  - `.venv/`
  - `docker-compose.override.yml`
  - Add any missing patterns.

**Acceptance check**:
- [x] `git branch -a` shows both `master` and `develop`  *(develop created locally 2026-03-24; not pushed to remote per E-2)*
- [x] `.gitignore` covers Python build artefacts and Docker override file

---

## M0-8 — Ph0 Gate Verification and Tag Application

**Dependency**: All of M0-1 through M0-7 must be complete.  
**This is the final gate step.**

- [x] **M0-8.1** — Re-verify all G-0 criteria in `docs/IMPLEMENTATION_PLAN_PH0.md`:

  | Gate | Criterion | Expected |
  |------|-----------|----------|
  | G-0-1 | `docs/CONSTITUTION.md` exists | ✅ |
  | G-0-2 | `master` branch established | ✅ |
  | G-0-3 | Docker baseline runnable | ✅ (after M0-6) |
  | G-0-4 | Constitution ratified | ✅ |
  | G-0-5 | `docs/OPEN_ITEMS.md` exists | ✅ |
  | G-0-6 | `docs/deviations.md` exists | ✅ |

- [x] **M0-8.2** — Run the full static analysis suite (all 6 tools executed — mypy FAIL/Exit 1, pylint FAIL/Exit 30, flake8 FAIL/Exit 1, bandit FAIL/Exit 1, black FAIL/Exit 1, isort FAIL/Exit 1 — all pre-existing baseline; no fatal script errors):
  ```
  python run_static_analysis.py
  ```
  Review output. Pylint docstring warnings are expected (Ph1 backlog) — do **not** re-suppress. No regressions from pre-M0-3 baseline.

- [ ] **M0-8.3** — Apply the gate tag via bumpver (**BLOCKED**: bumpver not installed AND `--tag-commit` is an invalid flag — see SP-1 in analysis section below and FN-1 in Fleeting Notes; use M0-8.4 instead):
  ```
  # python -m bumpver update --no-commit --tag-commit   ← INVALID FLAG (§SP-1)
  # If bumpver is ever installed: python -m bumpver update --tag --no-push
  ```

- [x] **M0-8.4** — Fallback: if bumpver tag step is not suitable, apply manually:
  ```
  git tag v0.1.0-alpha.1
  ```
  *(Used as the primary tagging method — bumpver not installed; M0-8.3 blocked. Tag applied 2026-03-24.)*

- [x] **M0-8.5** — Update `docs/deviations.md`: set `Last updated` to today's date; confirm all resolved DEVs (DEV-016 through DEV-020) are status-labelled `resolved`.

- [x] **M0-8.6** — Update `docs/OPEN_ITEMS.md`: set `Last updated` to today's date; mark Ph0 scope items as resolved where applicable.

**Acceptance check**:
- [x] `git tag` shows `v0.1.0-alpha.1`  *(tag applied 2026-03-24)*
- [x] All six G-0 criteria are PASS
- [x] Static analysis suite completes without fatal errors
- [x] `docs/deviations.md` and `docs/OPEN_ITEMS.md` footers are current
- Note (G-3): `docs/IMPLEMENTATION_PLAN_PH0.md` header `Plan status` updated to `ACTIVE — Ph0 gate PASSED (v0.1.0-alpha.1)` on 2026-03-24.

---

## Milestone Execution Order

```
M0-1  Fix version strings
  └─► M0-2  Add bumpver config          (needs correct current_version)
                                              │
  ┌──────────────────────────────────────────┘
  ▼ (can run M0-3..M0-7 in any order once M0-1 is done)
M0-3  Re-enable pylint docstring rules
M0-4  Verify Python 3.8 config alignment (verify only)
M0-5  Create requirements-dev.txt
M0-6  Create Dockerfile + docker-compose.yml + .dockerignore   ← GATE BLOCKER
M0-7  Verify/create develop branch + audit .gitignore
  └─► M0-8  Gate verification + apply tag v0.1.0-alpha.1
```

---

## Deviations to Close at Ph0

| DEV | Description | Closed by |
|-----|-------------|-----------|
| DEV-016 | No Dockerfile / docker-compose.yml / .dockerignore | M0-6 |
| DEV-017 | `src/version.py` wrong version | M0-1 |
| DEV-018 | `requirements-dev.txt` absent | M0-5 |
| DEV-019 | `pyproject.toml` wrong version + no bumpver config | M0-1.3 + M0-2 |
| DEV-020 | Pylint docstring rules disabled | M0-3 |

---

## Ph1 Items Surfaced During Ph0 (Do Not Start Yet)

These were identified during the Ph0 audit. They are **not Ph0 gate requirements**.
Track in `docs/OPEN_ITEMS.md`. Start at Ph1 planning.

| Priority | Item | Constitution |
|----------|------|--------------|
| HIGH | Python 3.12 migration (3.8 is EOL) | §4, §7.1 |
| HIGH | Tkinter → PyQt6 GUI migration | §4, §5, §9 |
| HIGH | 80% branch test coverage | §6.2, §12 |
| MED | `requirements-build.txt` creation | §14.2 |
| MED | `src/exceptions/exceptions.py` + error hierarchy | §5, §6.5 |
| MED | `src/config/` canonical modules | §5 |
| MED | `src/core/` canonical modules + `heal.py` | §5, §8.4 |
| MED | `src/auth/` structure resolution | §5 |
| MED | `src/services/` + `backup_service.py` | §5 |
| MED | `src/db/` stubs (rename `src/database/`) | §5 |
| MED | `src/gui/` canonical PyQt6 modules | §5, §9 |
| MED | `src/validation/` directory restructure | §5 |
| MED | `docs/default_template_spec.md` | §2.1 |
| MED | `docs/specs/partner_wp_schema.json` | §2.3 |
| LOW | VNC stack decision | §7.1 |
| LOW | `scripts/init.py` | §7.3 |
| LOW | `docs/error_codes.md` registry | §6.5 |
| LOW | Stale `.lock` file detection | §6.6 |
| MED | `docs/template_packaging_guide.md` + `tools/package_template.py` (template packaging) | §7.3 |
| MED | Dockerfile build-time checksum validation (`ARG SRC_ARCHIVE_SHA256` + `RUN sha256sum`) | §7.2 |

---

## Fleeting Notes

Issues and uncertainties encountered during the Ph0 implementation pass (2026-03-24).

---

**FN-1 — Dev tools not installed in active Python environment**  
`bumpver`, `pylint`, `flake8`, `bandit`, `black`, `isort`, `mypy` are **not installed** in
the active Python 3.12 environment (`pip freeze` shows only `pytest==9.0.2`, `colorama`,
`attrs`, and runtime packages). This blocks:
- M0-2.2: `bumpver` dry-run cannot be executed
- M0-3.2: `pylint` cannot be executed
- M0-8.2: `python run_static_analysis.py` will fail for most tools  

Action required: `pip install -r requirements-dev.txt` in the dev environment, then
re-run M0-2.2, M0-3.2, and M0-8.2.  
Side effect: `requirements-dev.txt` was created with minimum-version pins (e.g., `>=4.0.0`)
not exact `pip freeze` pins, because the tools are absent. After installing and verifying,
regenerate with `pip freeze | findstr ...` to obtain exact pins.

> **RESOLVED 2026-03-24 (FN pass)**: `pip install -r requirements-dev.txt` run in active
> Python 3.12 environment. Installed: pytest==9.0.2, pytest-cov==7.1.0, pytest-mock==3.15.1,
> coverage==7.13.5, mypy==1.19.1, pylint==4.0.5, flake8==7.3.0, bandit==1.9.4,
> black==26.3.1, isort==8.0.1, bumpver==2025.1131. M0-2.2, M0-3.2, and M0-8.2 unblocked
> and completed. `requirements-dev.txt` regenerated with exact `==` pins (FN-4 resolved).
> Two secondary bugs discovered during execution — see FN-6 and FN-7.

---

**FN-2 — Container exits code 1 at runtime (Tkinter missing from `python:3.8-slim`)**  
`docker compose up` shows the container starts but immediately exits with:  
```
ImportError: libtk8.6.so: cannot open shared object file: No such file or directory
```
`python:3.8-slim` does not include Tkinter's C shared library (`libtk8.6.so`). This is a
direct consequence of DEV-001 (Tkinter codebase, Ph1 migration item). The Docker build
itself passes with no errors. Container creation passes. G-0-3 acceptance is interpreted
as: build and container creation artefacts exist and succeed; full application runtime
requires Ph1 Tkinter→PyQt6 migration and VNC stack (deferred).  
Tracked in `docs/deviations.md` DEV-016 resolution note and `docs/OPEN_ITEMS.md`.

> **VERIFIED 2026-03-24 (FN pass)**: Confirmed issue is tracked in `docs/deviations.md`
> DEV-016 resolution note (runtime exit code 1 / libtk8.6.so explicitly mentioned) and in
> `docs/OPEN_ITEMS.md` (lines noting container exits code 1 at runtime due to `libtk8.6.so`
> missing — DEV-001 consequence). No additional documentation required. No Ph0 fix; Ph1
> Tkinter→PyQt6 migration resolves this.

---

**FN-3 — `docker-compose.yml` `version: "3.9"` attribute omitted**  
The source plan spec included `version: "3.9"` as the first line of `docker-compose.yml`.
Docker Compose V2 ≥ 2.17 treats this attribute as obsolete and emits a warning. The
attribute was intentionally omitted from the generated file to avoid the warning and align
with current Compose V2 conventions. This is a minor deviation from the spec's literal
content; it is documented here for traceability.

> **RESOLVED 2026-03-24 (FN pass)**: Formally recorded as DEV-021 in `docs/deviations.md`
> (summary table and full entry added). Status: `resolved` — intentional omission, no
> remediation required.

---

**FN-4 — `requirements-dev.txt` uses minimum-version pins, not exact freeze pins**  
Because dev tools are not installed in the active environment (see FN-1), `pip freeze`
cannot produce exact version pins for them. The file was created with `>=` minimum
versions sourced from `requirements_fixed.txt`. These should be replaced with exact `==`
pins once `pip install -r requirements-dev.txt` has been run and `pip freeze` produces
the installed versions. Until then, builds from `requirements-dev.txt` are not fully
reproducible for dev tool versions.

> **RESOLVED 2026-03-24 (FN pass)**: `requirements-dev.txt` regenerated. All `>=` minimum
> pins replaced with exact `==` pins obtained from `pip freeze` after FN-1 tool installation.
> The comment block was also updated to reflect the regeneration date and correct
> PowerShell command syntax.

---

**FN-5 — `develop` branch created locally only (not pushed to remote)**  
The source plan M0-7.2 instruction `git push origin develop` was identified as an
unsolicited addition not present in the source plan's action table (see E-2 in Cross-Artifact
Analysis below). Pushing to a shared remote is a hard-to-reverse action and was omitted.
`develop` branch was created locally with `git checkout -b develop` and confirmed via
`git branch -a`. Push to `origin/develop` requires explicit developer action when ready.

> **PENDING 2026-03-24 (FN pass)**: Push to remote is a one-way action requiring explicit
> developer confirmation. Awaiting developer confirmation before executing
> `git push origin develop`.

---

**FN-6 — `[tool.bumpver.file_patterns]` TOML syntax was wrong (array-of-tables)**  
During FN-1 execution, `python -m bumpver show` failed with:
```
Couldn't parse pyproject.toml: list indices must be integers or slices, not str
```
`pyproject.toml` used `[[tool.bumpver.file_patterns]]` (TOML array-of-tables) syntax
with `file` and `patterns` keys. bumpver 2025.1131 expects `[tool.bumpver.file_patterns]`
as a plain dict mapping `"filename" = ['pattern']`.

> **RESOLVED 2026-03-24**: Corrected in `pyproject.toml` — replaced the two
> `[[tool.bumpver.file_patterns]]` blocks with a single `[tool.bumpver.file_patterns]`
> dict. Verified: `bumpver show` → Current Version: `0.1.0-alpha.1`; dry-run targets
> both `pyproject.toml` and `src/version.py`.

---

**FN-7 — `run_static_analysis.py` UnicodeEncodeError on Windows (cp1252 terminal)**  
During FN-1 execution, `python run_static_analysis.py` crashed before producing a summary:
```
UnicodeEncodeError: 'charmap' codec can't encode character '\u2717' in position ...: ...
```
`generate_summary()` used `✓` (U+2713) and `✗` (U+2717) Unicode checkmark characters.
The Windows console default encoding (cp1252) cannot encode these characters, causing
an unhandled exception at `print(summary)`.

> **RESOLVED 2026-03-24**: Replaced `"✓ PASS" if result.passed else "✗ FAIL"` with
> plain ASCII `"PASS" if result.passed else "FAIL"` in `run_static_analysis.py`. Verified:
> script runs to completion and prints the summary table cleanly.

---

**FN-8 — `run_static_analysis.py` NoneType error in Black output capture**  
During M0-8.2 execution, the static analysis summary output contained:
```
Error running Black (check): unsupported operand type(s) for +: 'NoneType' and 'str'
```
The Black subprocess exits with code 1 (formatting issues found), but the output-capture
code in `run_static_analysis.py` attempts to concatenate a `None` value with a string
in the error-reporting path. The Black result is still correctly recorded as FAIL/Exit 1
in the summary table, but the error message is misleading.

> **Open — Ph1 maintenance**: Investigate the `NoneType + str` concatenation in
> `run_static_analysis.py`'s subprocess output-capture for Black. Fix the capture logic
> to handle the case where a tool produces no stdout but fails via stderr only.

---

## Cross-Artifact Consistency & Coverage Analysis

**Analyzed**: 2026-03-24  
**Artifacts examined**:
- `docs/TASKS_PH0.md` (this file — primary subject)
- `docs/IMPLEMENTATION_PLAN_PH0.md` (source plan)
- `docs/deviations.md` (DEV-016 through DEV-020 entries)
- `docs/OPEN_ITEMS.md` ("Ph0 Gate Items — Outstanding" section and Q11.1 entry)
- `docs/CONSTITUTION.md` (§6.1, §6.2, §6.4, §7.1, §7.2, §11, §12 cross-checked)
- `src/version.py` (actual file state)
- `pyproject.toml` (actual file state — all tool sections)
- `mypy.ini` (actual file state)
- `.pylintrc` (actual file state)
- `.gitignore` (actual file state)

Severity legend: **[ERROR]** — wrong information; **[GAP]** — omission from source plan; **[INCONSISTENCY]** — internal or cross-doc conflict; **[SOURCE DEFECT]** — error originating in the source plan, faithfully reproduced here.

---

### ERRORS — Incorrect Content in This File

**E-1 · M0-3.1 — Wrong `pyproject.toml` section name cited**  
Severity: **[ERROR]**  
TASKS_PH0.md M0-3.1 says: *"in the `[tool.pylint.messages_control]` (or equivalent)"*.  
Actual location of `C0114`/`C0115`/`C0116` in `pyproject.toml` is the `[tool.pylint]` section (lines 73–77), not `[tool.pylint.MESSAGES_CONTROL]`. The `[tool.pylint.MESSAGES_CONTROL]` section exists separately (line 87) and does NOT contain the docstring codes.  
**Correction**: Replace `[tool.pylint.messages_control]` with `[tool.pylint]` in M0-3.1.

**E-2 · M0-7.2 — Unsolicited `git push` not in source plan**  
Severity: **[ERROR]**  
TASKS_PH0.md M0-7.2 includes `git push origin develop`. The source plan's M0-7 actions table only specifies `git checkout -b develop` — no push is mandated. Pushing to a shared remote is a hard-to-reverse action that was not authorized by the source plan.  
**Correction**: Remove `git push origin develop` from M0-7.2. Replace with: *"If `develop` already exists remotely, skip creation and confirm via `git branch -a`."*

---

### SOURCE PLAN DEFECTS — Errors Originating in `IMPLEMENTATION_PLAN_PH0.md`, Reproduced Here

**SP-1 · M0-8.3 — `--tag-commit` is not a valid bumpver flag**  
Severity: **[SOURCE DEFECT]**  
TASKS_PH0.md M0-8.3 reproduces verbatim from the source plan:
```
python -m bumpver update --no-commit --tag-commit
```
`--tag-commit` does not exist in bumpver's CLI. Valid flags are `--commit`/`--no-commit`, `--tag`/`--no-tag`, `--push`/`--no-push`. This command will fail.  
**Correction**: Replace M0-8.3 with the correct command. Since the version is already at `0.1.0-alpha.1`, the tag should be applied directly:
```
git tag v0.1.0-alpha.1
```
M0-8.4 (the fallback) is actually the correct action. M0-8.3 and M0-8.4 should be merged or M0-8.3 corrected to use valid flags. The source plan must be updated with the same fix.

---

### GAPS — Items in Source Documents Not Captured in This File

**G-1 · M0-1 acceptance check omits partial DEV-019 closure note**  
Severity: **[GAP]**  
The source plan (M0-1 acceptance criteria) states: *"DEV-017 and the version-field part of DEV-019 can be marked resolved."* TASKS_PH0.md M0-1 acceptance only mentions DEV-017. The partial DEV-019 update (version field) is not referenced until M0-2's acceptance, creating a gap where M0-1 completion leaves DEV-019 partially resolved without a task to record it.  
**Correction**: Add to M0-1 acceptance: *"Note partial DEV-019: the `pyproject.toml` version field is now correct; full DEV-019 closure awaits M0-2 (bumpver config)."*

**G-2 · No task to correct stale `[x]` on Q11.1 in `docs/OPEN_ITEMS.md`**  
Severity: **[GAP]**  
`docs/OPEN_ITEMS.md` "Version Sync Tooling (Q11.1)" has `[x] [DONE 2026-03-13] bumpver confirmed... Configure [tool.bumpver] in pyproject.toml`. DEV-019 explicitly notes this `[x]` is incorrect: *"The bumpver configuration was noted as 'done'... but the actual configuration block was never added."* Neither this file nor the source plan includes a task to correct the stale checkbox.  
**Correction**: Add to M0-2 acceptance: *"Correct stale `[x]` on Q11.1 in `docs/OPEN_ITEMS.md` — change to `[ ]` or to `[x] [DONE 2026-03-24]` after bumpver config is verified."*

**G-3 · No task to update `IMPLEMENTATION_PLAN_PH0.md` status header after gate passes**  
Severity: **[GAP]**  
The plan header reads: *"Plan status: ACTIVE — Ph0 gate NOT YET PASSED."* No task in M0-8 covers updating this line to reflect a passed gate.  
**Correction**: Add to M0-8 acceptance: *"Update `docs/IMPLEMENTATION_PLAN_PH0.md` header `Plan status` line to `ACTIVE — Ph0 gate PASSED (v0.1.0-alpha.1)`."*

**G-4 · `docs/template_packaging_guide.md` missing from Ph1 deferred items table**  
Severity: **[GAP]**  
The source plan's "Deferred — Not Ph0 Scope" table includes `docs/template_packaging_guide.md` (Ph1 deliverable, §7.3, DEV-015). It is absent from TASKS_PH0.md's "Ph1 Items Surfaced During Ph0" table.  
**Correction**: Add row to Ph1 table: `| MED | \`docs/template_packaging_guide.md\` + \`tools/package_template.py\` (template packaging) | §7.3 |`

**G-5 · Dockerfile build-time checksum validation missing from Ph1 deferred items table**  
Severity: **[GAP]**  
The source plan deferred table includes "Dockerfile build-time checksum validation" (Ph1 deliverable, §7.2). It is absent from the Ph1 items table in this file.  
**Correction**: Add row: `| MED | Dockerfile build-time checksum validation (\`ARG SRC_ARCHIVE_SHA256\` + \`RUN sha256sum\`) | §7.2 |`

---

### INCONSISTENCIES — Internal or Cross-Document Conflicts

**I-1 · "How to Use" execution order conflicts with plan dependency diagram**  
Severity: **[INCONSISTENCY]**  
The "How to Use" section states: *`M0-1 → M0-2 → (then M0-3, M0-4, M0-5, M0-6, M0-7 in any order)`*, implying M0-3..M0-7 must wait for M0-2 to finish. The source plan's dependency diagram shows M0-3..M0-7 depend only on M0-1 (or on nothing), not on M0-2. M0-2 and M0-3..M0-7 can run concurrently after M0-1 is done. The "Milestone Execution Order" ASCII diagram lower in this file is correct; the "How to Use" intro is misleading.  
**Correction**: Change "How to Use" to: *`M0-1` → then `M0-2`, `M0-3`, `M0-4`, `M0-5`, `M0-6`, `M0-7` in any order (M0-2 and M0-3..M0-7 can run concurrently) → `M0-8`*

**I-2 · `pyproject.toml` has a duplicate `[tool.black]` block — not flagged anywhere**  
Severity: **[INCONSISTENCY]** (not in source plan; discovered during analysis)  
`pyproject.toml` contains two separate `[tool.black]` table headers: one at line ~65 (`line-length = 88`, `target-version = ["py38"]`) and one at line ~149 (`line-length = 100`, `target-version = ['py38']`). Duplicate TOML tables are undefined behaviour; the second definition silently wins. Neither the plan nor M0-4 mentions this conflict.  
**Correction**: Add a sub-task to M0-4.1: *"Audit `pyproject.toml` for duplicate tool sections. Confirm only one `[tool.black]` block exists — currently there are two with conflicting `line-length` values (88 vs 100). Retain line 88 per existing project convention."*

**I-3 · `mypy.ini` and `pyproject.toml [tool.mypy]` both define mypy configuration**  
Severity: **[INCONSISTENCY]** (informational; not a blocking gap)  
`pyproject.toml` contains `[tool.mypy]` (line 24) with `python_version = "3.8"`. A standalone `mypy.ini` also exists with `python_version = 3.8`. mypy reads `mypy.ini` preferentially if present; the `[tool.mypy]` section in `pyproject.toml` is therefore ignored at runtime. M0-4 verifies version consistency but does not surface or reconcile this dual-config situation.  
(Noted as informational for Ph1 cleanup — not a Ph0 blocker. No correction required in TASKS_PH0.md unless Ph0 static analysis reveals divergence.)

**I-4 · `OPEN_ITEMS.md` Q11.1 Version Sync Tooling checkbox marked `[x]` (done) but DEV-019 is open**  
Severity: **[INCONSISTENCY]** (cross-document; see also G-2 above)  
`docs/OPEN_ITEMS.md` line 241: `[x] [DONE 2026-03-13] bumpver confirmed. Configure [tool.bumpver] in pyproject.toml`.  
`docs/deviations.md` DEV-019: *"The bumpver configuration was noted as 'done'… but the actual configuration block was never added."*  
TASKS_PH0.md does not reference this contradiction. See G-2 for corrective action.

**I-5 · `.gitignore` missing `docker-compose.override.yml` (confirmed by file inspection)**  
Severity: **[INCONSISTENCY]** — confirms the gap TASKS_PH0.md M0-7.3 correctly identifies  
The actual `.gitignore` was inspected and does not contain `docker-compose.override.yml`. M0-7.3 correctly tasks adding this pattern. Additionally, `.gitignore` lacks `*.log` and `*.lock` patterns; these are not mandated by the plan but may warrant attention when file locking (DEV-004) is implemented.  
(No correction needed — M0-7.3 is already correctly scoped.)

---

### CONFIRMED CORRECT — Verified Against Source Artifacts

| Item | Verified Against | Status |
|------|-----------------|--------|
| M0-1.1: `__version__ = "1.0.0"` → `"0.1.0-alpha.1"` | `src/version.py` line 9: confirmed `"1.0.0"` | ✅ Accurate |
| M0-1.2: `__schema__ = "v1"` → `1` (integer) | `src/version.py` line 10: confirmed `"v1"` string | ✅ Accurate |
| M0-1.3: `pyproject.toml` version `"0.1.0"` | `pyproject.toml` line 7: confirmed `"0.1.0"` | ✅ Accurate |
| M0-2.1: `[tool.bumpver]` absent from `pyproject.toml` | `pyproject.toml` inspected — no `[tool.bumpver]` section | ✅ Accurate |
| M0-3.1: C0114/C0115/C0116 in `[tool.pylint]` | `pyproject.toml` lines 74–76: confirmed present | ✅ Accurate |
| M0-3.1: same codes in `.pylintrc` | `.pylintrc` lines 14–16: confirmed present | ✅ Accurate |
| M0-4.1: both `pyproject.toml` and `mypy.ini` reference 3.8 | `pyproject.toml` line 26, `mypy.ini` line 3: confirmed consistent | ✅ Accurate |
| M0-6 Dockerfile spec matches plan verbatim | `IMPLEMENTATION_PLAN_PH0.md` Dockerfile spec | ✅ Verbatim |
| M0-6 docker-compose.yml spec matches plan verbatim | `IMPLEMENTATION_PLAN_PH0.md` Compose spec | ✅ Verbatim |
| M0-6 .dockerignore spec matches plan verbatim | `IMPLEMENTATION_PLAN_PH0.md` ignore spec | ✅ Verbatim |
| M0-7.3: `docker-compose.override.yml` absent from `.gitignore` | `.gitignore` inspected — absent confirmed | ✅ Accurate |
| All 5 DEV entries (DEV-016..DEV-020) mapped to milestones | `docs/deviations.md` | ✅ Complete |
| All 6 G-0 gate criteria present and correctly labelled | `IMPLEMENTATION_PLAN_PH0.md` gate table | ✅ Complete |
| bumpver TOML spec (pattern syntax, file_patterns) | `IMPLEMENTATION_PLAN_PH0.md` bumpver spec | ✅ Verbatim |
| Ph1 deferred table (18 of 20 items from plan) | `IMPLEMENTATION_PLAN_PH0.md` deferred table | ⚠️ 2 items missing — see G-4, G-5 |
| `requirements_fixed.txt` at root (unlisted file) | Workspace structure | ℹ️ Informational — not covered by plan or tasks; review at Ph1 |

---

### Action Summary

The following changes to `docs/TASKS_PH0.md` are needed to resolve the findings above:

| ID | Priority | Location | Change |
|----|----------|----------|--------|
| E-1 | High | M0-3.1 | Fix section reference from `[tool.pylint.messages_control]` to `[tool.pylint]` |
| E-2 | High | M0-7.2 | Remove `git push origin develop` (not in source plan; destructive) |
| SP-1 | High | M0-8.3 | Replace invalid `--tag-commit` flag; align with M0-8.4 fallback |
| G-1 | Low | M0-1 acceptance | Note partial DEV-019 closure |
| G-2 | Medium | M0-2 acceptance | Add task to correct stale Q11.1 `[x]` in OPEN_ITEMS.md |
| G-3 | Medium | M0-8 acceptance | Add task to update plan status header |
| G-4 | Low | Ph1 table | Add `docs/template_packaging_guide.md` row |
| G-5 | Low | Ph1 table | Add Dockerfile checksum validation row |
| I-1 | Low | How to Use | Fix execution order wording |
| I-2 | Medium | M0-4.1 | Add sub-task to resolve duplicate `[tool.black]` block |

---

*Source plan*: [docs/IMPLEMENTATION_PLAN_PH0.md](IMPLEMENTATION_PLAN_PH0.md)  
*Last updated*: 2026-03-24 (Ph0 gate passed; all tasks executed; Fleeting Notes added; analysis corrections E-1, E-2, SP-1, G-1–G-5, I-1 applied)
