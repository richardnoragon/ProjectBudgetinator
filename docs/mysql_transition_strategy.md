# ProjectBudgetinator — JSON → MySQL Transition Strategy

**Governed by**: §4, §7, §8.3, §10, §12, `docs/CONSTITUTION.md`  
**Version in force**: `v0.1.0-alpha.2` → `v0.1.0-beta.1` (Ph2)  
**Branch**: `feature/ph2-foundation`  
**Status**: ACTIVE — **mandatory first commit of Ph2** (§12 constitutional mandate)  
**Companion documents**:
- `docs/IMPLEMENTATION_PLAN_PH2.md` — Ph2 design rationale (committed on same branch)
- `docs/TASKS_PH2.md` — Ph2 actionable task checklist
- `docs/OPEN_ITEMS.md` — deferred decisions and uncertainties raised here

> **Constitutional mandate (§12)**: *"The documented JSON→MySQL transition strategy is
> the first commit of Ph2 — it must be committed to `docs/` before any Ph2 sub-phase
> begins."* This document satisfies that mandate. No other Ph2 feature branch may merge
> to `develop` until `feature/ph2-foundation` is merged.

---

## 1. Coexistence Model

### 1.1 Principle

Ph2 introduces MySQL **alongside** the existing JSON journal system — it does **not**
replace it. The two systems coexist throughout Ph2. Full replacement of JSON journals
requires a future constitutional amendment and is explicitly **not** a Ph2 or Ph3
deliverable.

### 1.2 Event Routing

| Event type | Ph2 persistence target | Rationale |
|----|----|----|
| File open | **MySQL** (`file_events`) | File-level lifecycle events are low-frequency, structured, and suitable for relational storage. MySQL provides reliable ordering, querying, and future multi-user aggregation. |
| File save | **MySQL** (`file_events`) | Same rationale as file open. |
| File close | **MySQL** (`file_events`) | Same rationale as file open. |
| Cell edit (user changes a value) | **JSON journal** (`logs/user_actions/`) | Cell-level events are high-frequency and tightly coupled to the audit trail format defined in §8.3. Migrating them to MySQL requires schema design work beyond Ph2 scope. They remain in the existing JSONL journal per §8.3. |
| Admin actions (user creation, password change) | **JSON journal** (`logs/user_actions/`) | Same rationale as cell edits. No change in Ph2. |
| Startup heal events | **JSON journal** (`logs/user_actions/`) | Pre-authentication; MySQL connection may not yet be established. |

### 1.3 Coexistence Constraints

- `src/db/audit_repository.py` writes **only** file-level events (`file_events` table).
  It must not receive cell-level events.
- `src/utils/centralized_file_operations.py` remains the canonical file I/O module for
  all file read/write operations. MySQL interactions go through `src/db/` exclusively.
- Every file open/save/close in the application must produce a `file_events` record by
  Ph2 gate (gate criterion G-7).
- The coexistence model must not cause duplicate logging: if an event is written to
  MySQL, it is **not** also written to the JSONL journal for that same event type.
- Cell-level events remain **only** in the JSONL journal — they are never duplicated to
  MySQL in Ph2.

### 1.4 Future Migration Path (Post-Ph3 — Not in Scope)

Full migration of cell-level events to MySQL would require:
1. A constitutional amendment updating §8.3 (audit trail format).
2. A migration script to reprocess historical JSONL journals into MySQL.
3. A new constitutional section on journal retirement policy.

This work is explicitly deferred. Recording it here satisfies the coexistence model
documentation requirement.

---

## 2. Python Driver Selection

### 2.1 Candidates Evaluated

Three Python MySQL drivers were evaluated for Ph2 selection:

| Driver | Package (PyPI) | Language | License | Maintained |
|----|----|----|----|----|
| `mysql-connector-python` | `mysql-connector-python` | Pure Python (8.x) | GPL-2.0 / Commercial | Oracle; active |
| `PyMySQL` | `PyMySQL` | Pure Python | MIT | Community; active |
| `mysqlclient` | `mysqlclient` | C extension (wraps `libmysqlclient`) | LGPL-2.1 | Community; active |

### 2.2 Evaluation Criteria

Criteria were applied in priority order per §4 and project constraints:

1. **`python:3.12-slim` build compatibility** — Must install without adding system
   packages (`apt-get`, `build-essential`, C headers) to the Dockerfile. Any driver
   that adds build-time dependencies violates the minimal-image principle (§7.1).
2. **Python 3.12 wheel availability** — Must have a pre-built `.whl` for Python 3.12 on
   the target architecture (amd64 Linux), ensuring reliable `pip install` on the
   Docker build.
3. **License compatibility** — Must be compatible with internal use under GPL-3 (§14.4).
   GPL-or-LGPL drivers are acceptable for internal deployment; MIT is preferred.
4. **Maintenance status** — Active upstream maintenance; current release tested against
   MySQL 8.x.
5. **Performance adequacy** — Sufficient for the access pattern: low-frequency
   file-level events (open/save/close), no bulk inserts, no high concurrency.

### 2.3 Elimination Analysis

#### `mysqlclient` — ELIMINATED

`mysqlclient` is a C extension that wraps the MySQL C client library
(`libmysqlclient`). Building it on `python:3.12-slim` requires:
- `libmysqlclient-dev` (or `default-libmysqlclient-dev`)
- `build-essential`
- `pkg-config`

These additions increase the Docker image size and attack surface, violating the
minimal-image principle. Native packages introduced at build time persist in the
final image unless a multi-stage build with careful layer pruning is used. A
multi-stage build for this purpose is over-engineered given that pure-Python
alternatives exist.

**Eliminated: incompatible with `python:3.12-slim` clean build.**

#### `mysql-connector-python` — ELIMINATED

Oracle's `mysql-connector-python` 8.x (the modern PyPI package) is pure Python and
installs without system package dependencies. However:

- **License**: The package is released under GPL-2.0, with Oracle offering a commercial
  licence for non-GPL use cases. While GPL is acceptable for this internal deployment
  (§14.4 — private/internal use only; GPL v3 PyQt6 already in the stack), a MIT-licensed
  alternative with equivalent functionality is preferred to avoid future licence
  re-evaluation risk as the project evolves.
- **API stability**: `mysql-connector-python` has historically introduced breaking API
  changes between 8.x minor versions (e.g., the connector-C/pure split, the 8.0 → 8.1
  authentication plugin changes). The PyPI package naming has also changed (`mysql-connector`
  vs `mysql-connector-python`). This brittleness introduces unnecessary maintenance risk.
- **Authentication plugin**: MySQL 8.x defaults to `caching_sha2_password`. As of
  `mysql-connector-python` 8.x this is supported, but it has required SSL or explicit
  plugin configuration in some tested environments. See `docs/OPEN_ITEMS.md` OI-Ph2-MySQL-01.

**Eliminated: licence risk relative to MIT alternative; historical API brittleness; no
functional advantage for this access pattern.**

### 2.4 Selected Driver: `PyMySQL`

**Selected: `PyMySQL`** (PyPI: `PyMySQL`; SPDX: `MIT`)

#### Justification

| Criterion | Assessment |
|----|---|
| `python:3.12-slim` build | ✅ Pure Python — installs with `pip install PyMySQL` only; zero system package additions required |
| Python 3.12 wheel | ✅ `PyMySQL` 1.1.x provides a pure-Python `.whl`; tested against CPython 3.12 |
| License | ✅ MIT — no licence complications; preferred over GPL alternatives |
| Maintenance | ✅ Active; 1.1.x release targets MySQL 5.7, 8.0, and 8.4 |
| Performance | ✅ Adequate — file-level events are low-frequency; pure-Python overhead is negligible |
| MySQL 8.4 auth | ⚠️ `caching_sha2_password` requires explicit configuration or SSL; see OI-Ph2-MySQL-01 |

#### Binding Commitment (§12)

This selection is **binding** for M-Ph2-4. The driver version pin will be finalised
in M-Ph2-4.1 when `requirements.txt` is updated. If M-Ph2-4 evaluation surfaces a
blocking issue with `PyMySQL`, the alternative selection process must:
1. Update this document on `feature/mysql-introduction`.
2. Update `docs/CONSTITUTION.md §4` Technology Stack table in the same commit
   (constitutional prerequisite rule — §4, §12).

#### Constitutional Update Sequence (§4, §12)

When `PyMySQL` is added to `requirements.txt` in M-Ph2-4.1, the mandatory sequence is:
1. **First**: Update `docs/CONSTITUTION.md §4` Technology Stack table — row for
   "MySQL Driver" — from `TBD` to `PyMySQL <version> (MIT)`.
2. **Then** (same commit or immediately after on the same branch): Add `PyMySQL==<version>`
   to `requirements.txt`.

Adding the driver to `requirements.txt` before the constitutional update is a gate
blocker (§4, §12 G-14 sequence rule).

---

## 3. Schema Design Overview

### 3.1 Design Principles

- Schema is defined and owned by `src/db/schema.py`.
- All DDL is executed via migration functions in `src/db/schema.py`; no ad-hoc DDL
  elsewhere.
- Migration state is tracked in the `schema_version` table.
- All foreign keys use `ON DELETE RESTRICT` — orphaned records are never silently
  cascaded.
- All `DATETIME` columns storing application timestamps use microsecond precision
  (`DATETIME(6)`) to support proper ordering when multiple events occur within the
  same second.
- Table and column names use `snake_case`; no quoting required for standard names.
- Character set: `utf8mb4`; collation: `utf8mb4_unicode_ci` (supports full Unicode
  including supplementary characters in filenames and usernames).

### 3.2 Ph2 Tables

#### `schema_version` — Migration Tracking

```sql
CREATE TABLE schema_version (
    id            INT UNSIGNED   NOT NULL AUTO_INCREMENT,
    version       VARCHAR(32)    NOT NULL,
    applied_at    DATETIME(6)    NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    description   VARCHAR(255)   NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_schema_version (version)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
```

Migration logic in `src/db/schema.py` checks this table on every startup (after
connection is established). If the current application version's schema is not present,
the appropriate DDL migration function runs and inserts a new `schema_version` row.

Initial row inserted when the Ph2 schema is first created:
```
version       = "ph2-001"
description   = "Initial Ph2 schema: schema_version, workbooks, file_events"
```

#### `workbooks` — Workbook Metadata

```sql
CREATE TABLE workbooks (
    id                   INT UNSIGNED   NOT NULL AUTO_INCREMENT,
    filename             VARCHAR(512)   NOT NULL,
    template_id          VARCHAR(128)   NOT NULL,
    template_checksum    CHAR(64)       NOT NULL,
    schema_version_str   VARCHAR(32)    NOT NULL,
    created_at           DATETIME(6)    NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    last_seen_at         DATETIME(6)    NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
                             ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    UNIQUE KEY uq_workbook_filename (filename)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
```

`filename` stores the basename of the workbook file (e.g., `budget_2026_proj_alpha.xlsx`).
`template_checksum` stores the SHA-256 hex digest of the template used when the workbook
was first opened (§7.3).

#### `file_events` — File-Level Audit

```sql
CREATE TABLE file_events (
    id            BIGINT UNSIGNED   NOT NULL AUTO_INCREMENT,
    workbook_id   INT UNSIGNED      NOT NULL,
    event_type    ENUM('open', 'save', 'close') NOT NULL,
    username      VARCHAR(128)      NOT NULL,
    app_version   VARCHAR(32)       NOT NULL,
    session_id    CHAR(36)          NULL,
    occurred_at   DATETIME(6)       NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    KEY idx_file_events_workbook (workbook_id),
    KEY idx_file_events_occurred (occurred_at),
    CONSTRAINT fk_file_events_workbook
        FOREIGN KEY (workbook_id)
        REFERENCES workbooks (id)
        ON DELETE RESTRICT
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
```

`session_id` is a UUID generated at application startup; it groups all events within
one run of the application. It may be `NULL` for events generated before the session
UUID feature is implemented.

`username` is the authenticated login username (§8.3).

### 3.3 Migration Strategy

Migration is **application-managed** (not a separate tool):
1. On each application startup, `src/db/schema.py` is called after the MySQL
   connection is established.
2. It queries `schema_version` for the highest `version` value.
3. If the expected schema version is absent, the delta DDL runs and a new
   `schema_version` row is inserted.
4. If the connection is unavailable, the application **raises `DatabaseError`** and
   does not attempt to start without MySQL (MySQL is a hard dependency in Ph2).

Migration functions follow the naming convention:
`migrate_<from_version>_to_<to_version>(connection) -> None`

The initial creation function (from no schema to "ph2-001") is named:
`create_initial_schema(connection) -> None`

No third-party migration framework (Alembic, Liquibase, Flyway) is introduced in Ph2.
If schema complexity warrants a framework, add it as an OPEN_ITEM for Ph3 gate evaluation.

---

## 4. Docker Compose Integration Plan

### 4.1 MySQL Service Definition

The following service definition is added to `docker-compose.yml` in M-Ph2-4.4:

```yaml
services:
  db:
    image: mysql:8.4.3
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    volumes:
      - mysql_data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost",
             "-u", "root", "-p${MYSQL_ROOT_PASSWORD}"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 30s

  app:
    build: .
    depends_on:
      db:
        condition: service_healthy
    environment:
      DB_HOST: db
      DB_PORT: 3306
      DB_NAME: ${MYSQL_DATABASE}
      DB_USER: ${MYSQL_USER}
      DB_PASSWORD: ${MYSQL_PASSWORD}
    # ... existing volumes, user:, display settings unchanged

volumes:
  mysql_data:
  # ... existing named volumes unchanged
```

**Service name**: `db` (not `mysql`) — avoids confusion with the `mysql` CLI tool inside
the container; consistent with standard Compose conventions.

### 4.2 Application → Database Connection

`src/db/connection.py` reads connection parameters from environment variables only:

| Environment variable | Source | Notes |
|----|----|----|
| `DB_HOST` | `docker-compose.yml` (literal `db`) | Service name of the MySQL container |
| `DB_PORT` | `docker-compose.yml` (literal `3306`) | Default MySQL port |
| `DB_NAME` | `docker-compose.yml` (from `${MYSQL_DATABASE}`) | Database name |
| `DB_USER` | `docker-compose.yml` (from `${MYSQL_USER}`) | Application DB user |
| `DB_PASSWORD` | `docker-compose.yml` (from `${MYSQL_PASSWORD}`) | Application DB password |

`src/db/connection.py` uses `os.environ.get()` for each variable. If any required
variable is absent, it raises `DatabaseError` with a clear message naming the missing
variable. Credentials are read once at connection initialisation and never stored as
module-level globals.

### 4.3 Named Volume

`mysql_data` is a Docker-managed named volume:
- Mount path inside the MySQL container: `/var/lib/mysql`
- Data persists across container restarts.
- Volume is **not** bind-mounted to a host path (avoids UID/GID permission issues on
  Linux hosts that plagued the workbook volume).
- In development, volume can be reset with `docker compose down -v` (destroys all data;
  development only).

### 4.4 `depends_on` Health Check Requirement

The `app` service must not start until the `db` service is healthy. This is enforced
with `condition: service_healthy` in `depends_on`. Without this, the application will
attempt to connect to MySQL before the server is ready and fail with a connection error.

The health check uses `mysqladmin ping` which confirms the MySQL server is accepting
connections, not merely that the container process has started.

### 4.5 Development Override (`docker-compose.dev.yml`)

No MySQL-specific overrides are required in `docker-compose.dev.yml` for Ph2. The
development environment uses the same MySQL configuration as production. The `.env`
file (dev) provides the credential values.

If a seed SQL script is needed for development (pre-populating test workbook records),
it may be added to `docker-compose.dev.yml` as a bind-mount to
`/docker-entrypoint-initdb.d/`. This is deferred to M-Ph2-4 if needed; capture in
`docs/OPEN_ITEMS.md` if required (OI-Ph2-MySQL-03).

---

## 5. Credential Management

### 5.1 Prohibition on Hardcoded Credentials

MySQL credentials must **never** be hardcoded in any file in the repository. This is a
gate blocker; any hardcoded credential discovered before or during the Ph2 gate review
must be rotated and the finding documented as a deviation entry.

Files that must never contain credential values:
- `Dockerfile`
- `docker-compose.yml`
- `docker-compose.dev.yml`
- Any file in `src/`
- Any file in `scripts/`
- Any file in `docs/`

### 5.2 Development Environment: `.env` File

In development, MySQL credentials are supplied via a `.env` file at the repository root.
Docker Compose automatically loads this file when it is present.

**`.env` is in `.gitignore` and must never be committed.**

The `.gitignore` addition required (to be confirmed in M-Ph2-4.4):
```
# MySQL / database credentials (development)
.env
```

> **Note**: The current `.gitignore` contains `.env/` (directory) and `.env.local` but
> NOT a bare `.env` file entry. This gap must be closed as part of M-Ph2-4.4.
> See `docs/OPEN_ITEMS.md` OI-Ph2-Cred-01.

A committed placeholder file **`.env.example`** documents the required variables:

```dotenv
# ProjectBudgetinator — MySQL credentials example
# Copy this file to .env and fill in real values.
# NEVER commit .env to version control.

MYSQL_ROOT_PASSWORD=change_me_root
MYSQL_DATABASE=projectbudgetinator
MYSQL_USER=pb_app
MYSQL_PASSWORD=change_me_app
```

`.env.example` **is** committed to the repository (it contains only placeholder values).

### 5.3 Production Environment: Docker Secrets

In production deployment, credentials are supplied via Docker secrets (not environment
variables). Docker Compose `secrets:` syntax passes secret files into the container at
runtime; the application reads from the secret file paths rather than environment
variables.

The exact Docker secrets configuration (secret file naming, `src/db/connection.py`
secrets-path fallback) is deferred to M-Ph2-4.4. The principle is established here.
See `docs/OPEN_ITEMS.md` OI-Ph2-Cred-02.

### 5.4 `accounts.json` Remains Separate

MySQL does **not** store user credentials. `accounts.json` remains the sole store of
Argon2id PHC strings and `mfa_secret` values (§10). This is a constraint, not a
deferral. Mixing auth credentials into the workbook-metadata database is out of scope
for all Ph2 through Ph3 milestones.

---

## 6. Open Items and Uncertainties Raised

The following items were identified during the preparation of this strategy document.
All are logged in `docs/OPEN_ITEMS.md` with the OI reference shown.

| Reference | Title | Phase | Blocker? |
|----|----|----|---|
| OI-Ph2-MySQL-01 | `caching_sha2_password` authentication plugin compatibility with PyMySQL on MySQL 8.4.3 | Ph2 (M-Ph2-4.1) | Yes — blocks M-Ph2-4.1 connection testing |
| OI-Ph2-MySQL-02 | PyMySQL exact version pin (`PyMySQL==?`) — confirm latest stable with MySQL 8.4.3 | Ph2 (M-Ph2-4.1) | Yes — blocks `requirements.txt` update |
| OI-Ph2-MySQL-03 | Development seed SQL script need assessment — pre-populate `workbooks` for development testing | Ph2 (M-Ph2-4.4) | No — optional |
| OI-Ph2-Cred-01 | `.gitignore` missing bare `.env` entry — gap must be closed in M-Ph2-4.4 before credentials file is created | Ph2 (M-Ph2-4.4) | Yes — security gate blocker |
| OI-Ph2-Cred-02 | Docker secrets exact configuration for production credential injection in `src/db/connection.py` | Ph2 (M-Ph2-4.4) | No — production hardening; acceptable to resolve at gate review |

---

## 7. Migration Checklist for Maintainers

This checklist summarises the sequence of changes that implement this strategy across
the Ph2 milestones. It is informational only — the authoritative task list is
`docs/TASKS_PH2.md`.

- [ ] **M-Ph2-0** (this document) — Establish strategy; merge `feature/ph2-foundation` first
- [ ] **M-Ph2-4.1** — Select PyMySQL version; update `CONSTITUTION.md §4` first; add to `requirements.txt`
- [ ] **M-Ph2-4.2** — Implement `src/db/connection.py` using PyMySQL; env-var only credential sourcing
- [ ] **M-Ph2-4.3** — Implement `src/db/schema.py` with initial DDL (`create_initial_schema`) and migration check
- [ ] **M-Ph2-4.4** — Update `docker-compose.yml` with `db` service; add `mysql_data` volume; create `.env.example`; add `.env` to `.gitignore` (OI-Ph2-Cred-01)
- [ ] **M-Ph2-4.5** — Implement `src/db/audit_repository.py` `AuditRepository.record_file_event()`
- [ ] **M-Ph2-4.6** — Call `AuditRepository.record_file_event()` from all open/save/close handlers; write integration tests
- [ ] **M-Ph2-8** — Verify gate criterion G-7 (every file open/save/close produces a `file_events` record; integration tests pass)
