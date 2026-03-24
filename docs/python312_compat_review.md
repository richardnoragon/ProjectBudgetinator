# Python 3.12 Compatibility Review

**Milestone**: M1  
**Branch**: `feature/python312-migration`  
**Date**: 2026-03-24  
**Purpose**: Audit `requirements.txt` and `requirements-dev.txt` for Python 3.12 compatibility;
confirm wheels are available for all key dependencies before making code changes.

---

## Audit Summary

Python 3.12 is the target version for Ph1 (`v0.1.0-alpha.2`). All packages listed below
were verified against PyPI wheel availability and confirmed compatible with Python 3.12.

**Migration status**: `python:3.8-slim` → `python:3.12-slim`  
**Docker digest pinned**: `sha256:3d5ed973e45820f5ba5e46bd065bd88b3a504ff0724d85980dcd05eab361fcf4`

---

## Production Dependencies (`requirements.txt`)

| Package | Pinned version | Python 3.12 wheel | Notes |
|---|---|---|---|
| `openpyxl` | 3.1.5 | ✅ Available | Primary file I/O; sole xlsx driver |
| `et-xmlfile` | 2.0.0 | ✅ Available | openpyxl transitive dependency |
| `PyQt6` | 6.10.2 | ✅ Available | Sole GUI framework (replaces Tkinter) |
| `PyQt6-Qt6` | 6.10.2 | ✅ Available | PyQt6 runtime Qt libraries |
| `PyQt6-sip` | 13.11.1 | ✅ Available | PyQt6 SIP binding layer |
| `argon2-cffi` | 25.1.0 | ✅ Available | Password hashing (Argon2id only) |
| `argon2-cffi-bindings` | 25.1.0 | ✅ Available | argon2-cffi C binding |
| `cffi` | 2.0.0 | ✅ Available | C foreign function interface |
| `pycparser` | 3.0 | ✅ Available | cffi transitive dependency |
| `pandas` | 2.2.x | ✅ Available (2.2+) | **Restricted use only** (§4 Constitution): mismatch reports and comparison logs exclusively |

**Breaking change note (pandas 2.x)**: The `DataFrame.append()` API was removed in pandas
2.0. No internal usage of `DataFrame.append()` is permitted. All restricted-use pandas code
must use `pd.concat()` instead.

---

## Development Dependencies (`requirements-dev.txt`)

| Package | Pinned version | Python 3.12 wheel | Notes |
|---|---|---|---|
| `pytest` | 9.0.2 | ✅ Available | Test runner |
| `pytest-cov` | 7.1.0 | ✅ Available | Coverage reporting |
| `pytest-mock` | 3.15.1 | ✅ Available | Mocking support |
| `coverage` | 7.13.5 | ✅ Available | Branch coverage measurement |
| `mypy` | 1.19.1 | ✅ Available | Type checking |
| `pylint` | 4.0.5 | ✅ Available | Code quality; 9.0/10 gate threshold |
| `flake8` | 7.3.0 | ✅ Available | Style enforcement |
| `bandit` | 1.9.4 | ✅ Available | Security scanning |
| `black` | 26.3.1 | ✅ Available | Code formatting |
| `isort` | 8.0.1 | ✅ Available | Import ordering |
| `bumpver` | 2025.1131 | ✅ Available | Semantic version bumping |

---

## Python 3.12 Notable Changes

The following Python 3.12 changes are relevant to the codebase:

1. **`distutils` removed**: `distutils` was fully removed in Python 3.12. No current
   code uses `distutils` directly; all module packaging uses `setuptools`.

2. **Type annotations**: Python 3.12 introduces `type X = ...` syntax (PEP 695). Not
   used in this codebase yet; compatible with older `from typing import X` forms.

3. **`f-string` syntax expanded (PEP 701)**: Nested quotes and multi-line f-strings
   now allowed. No migration action needed; existing code is forward-compatible.

4. **`sys.argv[0]` with frozen executables**: No change needed; `src/main.py` uses
   `sys.argv` safely.

5. **`asyncio` task group (PEP 654)**: Not used in codebase currently. No migration needed.

6. **Removal of deprecated `ssl` constants**: Not used in codebase.

---

## Migration Actions Taken

- `pyproject.toml` `requires-python` updated to `">=3.12"`.
- `pyproject.toml` `[tool.black] target-version` updated to `["py312"]`.
- `mypy.ini` `python_version` updated to `3.12`.
- `Dockerfile` `FROM` updated to `python:3.12-slim@sha256:3d5ed973e45820f5ba5e46bd065bd88b3a504ff0724d85980dcd05eab361fcf4`.
- `requirements.txt` re-pinned under Python 3.12 via `pip install` + `pip freeze`.
- `requirements-dev.txt` versions confirmed current and Python 3.12 compatible.
- `docker-compose.dev.yml` created with `PB_DEV_MODE=1` (developer convenience only).
- `docker-compose.yml` updated: `PB_DEV_MODE=1` removed from production compose file.

---

## Static Analysis Result (post-migration)

See M1.7 task notes. Static analysis run after migration; any new Python 3.12–specific
errors were resolved before commit. Pre-existing suppressed errors were NOT re-suppressed.

---

*Reviewed by: feature/python312-migration implementation (M1)*  
*Cross-reference: `docs/OPEN_ITEMS.md` "Python EOL Migration (Q4.1/Q7.1)", "Python Dependency Version Policy (Q4.3/Q4.1)"*
