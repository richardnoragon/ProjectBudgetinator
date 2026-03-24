# ProjectBudgetinator — Project Constitution
**Governing Principles & Development Guidelines**

| Field         | Value                                      |
|---------------|--------------------------------------------|
| Project       | ProjectBudgetinator                        |
| Author        | Richard Noragon                            |
| Version       | v0.1.0-alpha.1                             |
| Created       | 2026-03-12                                 |
| Last Updated  | 2026-03-24 (Ph0 gate complete; Ph1 now active — `v0.1.0-alpha.1` tagged on `master`; all Ph0 tasks complete, remaining open items deferred to Ph1) |
| Review Cycle  | End of each Phase                          |
| Status        | Active — Alpha (Ph1 in progress)           |

> **Note:** `Last Updated` must be updated every time any line of this document
> changes — not only on version bumps. Update it manually when editing the
> constitution; `bumpver update` also refreshes it automatically on version bumps.

---

## 1. Mission Statement

ProjectBudgetinator exists to replace Microsoft VBA macro-driven Excel workflows with a
maintainable, user-friendly, Docker-portable Python application. It empowers users who
have standard office IT skills — including **drag-and-drop of `.xlsx` files onto the
application window** (the drop target is the **main window when the main window has
focus and no modal dialog is open**; drag-and-drop is not active while any modal
dialog is displayed — drops during a modal state are silently discarded) or the **File → Open menu item** as file-open triggers — and committed keyboard navigation (**Tab**
between cells, **Shift+Tab** for reverse traversal, **arrow keys** to move, **Enter**
to confirm an edit) — to create, edit, open, and save structured `.xlsx` files
in a guided environment. **Each workbook file may
be open for editing in only one application instance at a time** (enforced via
per-file `.lock` files — see §6.6). Multiple application instances may run
concurrently, each with its own workbook. **When a workbook is already open and the
user drops a new `.xlsx` file onto the window (or uses File → Open), the application
automatically opens a second instance for that file **via a `subprocess` call
(re-invoking the application entry point with the new file path as a named argument:
`python /absolute/path/to/main.py --open <absolute_path>`)** — launched using
`sys.executable` and the **runtime-resolved absolute filesystem path** to `main.py`
(computed as `Path(__file__).resolve().parent / "src" / "main.py"` in the parent
process); **no wrapper script is used**. **This spawn formula is authoritative and
locked-in for Ph1–Ph4; code must use it verbatim. Any change to the entry-point
location or invocation style requires a constitutional amendment before implementation.**
A relative path (`src/main.py`) is not used
because it is unstable across Docker, VNC, and user-initiated working-directory changes. The spawned
process inherits the **full environment of the parent** (including `DISPLAY`, all
Docker volume mounts, `PYTHONPATH`, and Python path); no explicit environment construction is
performed. **`PYTHONPATH` is inherited exactly as-is without sanitisation or
validation. If the host has set an incompatible `PYTHONPATH`, import failures in the
child process are an accepted risk and are considered host-environment
misconfiguration, not application defects.** `main.py` declares this argument via
`argparse`; direct positional arguments are not supported. `--open` is an optional
named argument taking a single absolute path value; if omitted, the launcher starts
normally without pre-opening a file.
**Subprocess launch failure mode**: if the `subprocess` call raises `OSError`,
`FileNotFoundError`, or signals a non-zero exit before `--open` is processed, the
parent instance: (1) logs the absolute path attempted and the exception at `ERROR`
level; (2) shows a non-fatal user dialog:
*"Unable to open file in a new window. Please open it manually."*;
(3) does not crash; (4) does not retry. No automatic fallback is spawned.
The current instance remains unchanged.
**Post-spawn responsibility**: if the subprocess launches successfully and begins
processing `--open`, the parent has no further responsibility. The parent does not
monitor the child's post-startup lifecycle; any failure the child encounters after
successfully starting (e.g., failing to open the target file) is handled by the child
instance according to its own UI rules — no notification is sent to the parent.
**If no workbook is open, the current instance
opens the dropped file directly; the multi-instance rule applies only when an active
workbook is already loaded.** If that file carries an active `.lock` held by another
running instance, the normal "file is locked" workflow applies (§6.6); the multi-instance
spawn rule is not triggered when the current instance is empty. **"Empty" means no
workbook is open AND the startup checklist has been dismissed — an instance that is
mid-startup (startup checklist is displaying but not yet dismissed by the user) is
treated as a live, non-empty instance, and a second instance is spawned for any
new file request during that window.** A no-workbook-open state is a normal, fully
operational state; the main window is functional. File menu items that do not
require an open workbook remain accessible; items that require an open workbook are
**disabled and grayed out** when no workbook is open (see §9.1 for the per-item
rules). Until the Phase 2 permission model is defined, all menu items are treated as
permitted unless explicitly marked otherwise in §9.1 or later sections. Graying out
based on user permissions occurs only once the Phase 2 permission model is implemented.
Changing a value in one table automatically propagates to all related tables (the set
of related tables is fully determined by the template's mask rules; users cannot define
relationships). Built-in plausibility
checks fire at the input boundary:
- **Hard block**: format validation (e.g., a cell expecting `WP1` format rejects `WP!`);
  the value cannot enter the data model until corrected.
- **Soft warning**: value is technically valid but unusual (e.g., a negative currency
  value that would not normally appear); the user is warned and may choose to proceed.
A guided onboarding flow is provided for first-time users.

---

## 2. Core Project Purposes

### 2.1 — Template Authoring (CREATE)
The application shall provide a first-class workflow for creating a new `.xlsx` template:
- Define table structures, headers, data types, and relationships using a **PyQt6 table
  editor** (an in-app interactive table where columns, headers, and data types are defined
  row by row). **"Relationships" here means the mask rules that govern cross-table
  propagation (§5.1 — same concept, different term).** The table editor does not
  generate Python mask code; masks are authored separately in the `_rules.py` companion
  module after the table structure is saved.
- Save the resulting file as the canonical template for the project.
- **Exactly one template is active per application instance at any time.** Only one
  template **`.xlsx` file** (plus its companion `_rules.py`) exists in `/app/templates/`
  at a time.
- The canonical template is stored in the Docker volume at `/app/templates/`.
- The template is a **package**: the `.xlsx` structure file plus its accompanying
  business logic (masks, validation rules, plausibility checks), versioned and
  distributed together with the template file.
- The template is the schema contract; all file open operations are validated against it.
- **A template may only be replaced when no workbooks are open in any running
  application instance.** This is the definitive rule: even if the saving instance
  itself has no workbook open, template replacement is blocked if any other running
  instance has a workbook open. **The cross-instance check uses the same per-file
  `.lock` sentinel mechanism defined in §6.6**: the template-save operation scans for
  any active workbook `.lock` files before proceeding. **Only `/app/workbooks/` is
  scanned** — the application only opens workbook files located in `/app/workbooks/`;
  files must be placed there before opening. No separate IPC mechanism is introduced;
  the check is not deferred. This keeps multi-instance behaviour consistent,
  deterministic, and fully governed by the existing file-locking model.
- **Cross-instance template notification**: when a new template is saved, all running
  application instances are notified — **including the saving instance itself**. Every
  instance with an open workbook (including the saving instance if it has one open)
  displays a persistent warning banner:
  *"A new template has been installed. Close your workbook to reload the updated template."*
  **Exception: the saving instance suppresses this banner.** It has just written the new
  template and already has it loaded; displaying the banner to itself would be redundant
  and confusing. The saving instance must still acknowledge the sentinel (for uniform,
  stateless cross-instance behaviour) but must not show the banner.
  On workbook close, the instance reloads the new template automatically. The
  inter-instance notification mechanism is a **shared sentinel file in
  `/app/templates/`** (e.g., `template_update.sentinel`). Each running instance polls
  for this file at a configurable interval (default: 5 seconds). The sentinel file is
  written by the saving instance immediately after template replacement and removed
  once all instances have acknowledged it. **Each instance independently evaluates
  whether all registered instances have acknowledged the update; the first instance
  to observe "all acknowledged" removes the sentinel file. Deletion is best-effort
  and idempotent: `FileNotFoundError` is silently ignored (another instance may have
  deleted it first). Sentinel acknowledgement is subject to a bounded acknowledgement
  timeout (TTL): after expiry, any instance that detects the timeout may remove the
  sentinel and treat the rollout as complete with partial acknowledgement. Expired
  sentinels do not block future template installations — on each new install, any
  existing sentinel older than the TTL is auto-cleaned before a new sentinel is
  created.** The polling interval default is 5 seconds. **No default TTL is defined;
  the TTL must be explicitly set when the OPEN_ITEM is resolved and must not be
  provisionally defaulted. The TTL is stored as a `ttl:` metadata field in the
  resolved OPEN_ITEM entry in `docs/OPEN_ITEMS.md`; it is governance metadata, not
  a runtime configuration value. The developer resolving the item is responsible for
  setting the TTL at the moment of resolution.** The polling interval and TTL are both OPEN_ITEMS for the
  Ph1 implementation.
- **Saving a new template replaces the existing one.** The previous template `.xlsx`
  and its companion `_rules.py` are renamed with an ISO 8601 timestamp suffix and
  moved **atomically** to `/app/templates/archive/` (e.g.,
  `template_2026-03-14_archived_20260315_120000.xlsx` and
  `template_2026-03-14_archived_20260315_120000_rules.py`). Both files are always
  archived together in a single atomic operation; partial archives are not permitted.
  **Archive filename collision**: if an archive file with the same timestamp already
  exists (e.g., two archives within the same second), the second and subsequent
  entries receive an incrementing counter suffix: `_1`, `_2`, etc. (e.g.,
  `template_2026-03-14_archived_20260315_120000_1.xlsx`). Silent overwrite is not
  permitted.
  (**'Atomic' here means best-effort with rollback on partial failure — not strict
  ACID atomicity, which is not achievable across two separate filesystem renames.
  'Treated as a unit' is the intended meaning; the rollback mechanism below is the
  enforcement.**)
  **Rollback on partial failure**: if the `.xlsx` rename succeeds but the `_rules.py`
  rename fails, the application performs a rollback — the already-renamed `.xlsx` is
  restored to its pre-archive name. If rollback also fails, the condition is logged at
  `CRITICAL` level and template installation is blocked until the directory state is
  manually resolved. **A rollback failure blocks further template installation only;
  the application continues operating normally with the previously active template.**
  Partial-archive detection is included in startup heal (§8.4).
  All previously saved workbook files are subsequently re-validated against the new
  template on next open; mismatches are handled per §2.2b.
- **Orphaned template detection**: if `/app/templates/` contains only one file of the
  expected pair (`.xlsx` without its companion `_rules.py`, or `_rules.py` without
  its `.xlsx`), the incomplete file is treated as an **orphan**. Pairing is determined
  by **exact base-name match**: `template_2026-03-14.xlsx` is paired with
  `template_2026-03-14_rules.py`. If only one of the pair is present, it is orphaned.
  If multiple `.xlsx` files exist alongside a single `_rules.py`, the unpaired `.xlsx`
  files are each treated as orphans independently. **Under normal operation, only one
  template `.xlsx` file exists in `/app/templates/` at a time. Multiple `.xlsx` files
  are not reachable via any normal in-app code path; their presence indicates a
  corruption scenario (e.g., a crash mid-archive, manual host-side volume placement,
  or an external Docker volume copy-in). The orphan-detection logic for multiple
  `.xlsx` files is purely defensive corruption handling.** Before installing a
  new template, the application detects this condition, moves the orphaned file to
  `/app/templates/archive/` with `_ORPHANED` appended before the extension (e.g.,
  `template_2026-03-14_ORPHANED.xlsx`), and logs the event at `WARNING` level. A
  user-visible warning dialog appears: *"The previous template installation was
  incomplete and has been archived as orphaned. Proceed with template installation?"*
  — **Proceed** / **Cancel** buttons. On cancel, no installation occurs (the orphaned
  file remains in `archive/`). **Orphaned `_rules.py` (present without its paired
  `.xlsx`)**: such a file is archived to `/app/templates/archive/` with `_ORPHANED`
  appended before the extension (e.g., `template_2026-03-14_ORPHANED_rules.py`) and
  does **not** trigger the bundled template copy — the existing template state is left
  intact, and no warning dialog is shown unless the user is actively installing a new
  template. The bundled template copy is triggered only when **no valid complete
  template remains** in `/app/templates/` after all orphan cleanup (i.e., no paired
  `.xlsx` + `_rules.py` exists). If no valid complete template remains after archiving
  (i.e., no paired `.xlsx` + `_rules.py` is present in `/app/templates/`), **the
  application reverts to first-run semantics and installs the bundled template from
  the Docker image**. File → Open and Create-from-Template are never blocked
  indefinitely by orphan cleanup alone; the bundled template is the guaranteed
  last-resort fallback.
- The application is **delivered with a default template pre-installed** in
  `/app/templates/`. First launch always has a template available. **On first run,
  if `/app/templates/` is empty, the bundled template is copied from the Docker image
  into the volume; this copy step is part of startup heal (§8.4). If
  `/app/templates/` is non-empty on first run (e.g., contains only orphaned or
  partial files), orphan-detection and startup-heal cleanup logic runs first;
  if cleanup removes all templates and no valid template remains, the application
  then performs the bundled template copy as if it were a clean first run.** The content of the
  default template (sheet names, columns, data types, initial structure) is defined in
  a **living specification document** (`docs/default_template_spec.md`) that evolves
  over time alongside the project; it is not fixed in this constitution.
  **`docs/default_template_spec.md` must exist before the Ph1 gate.** Ph1 requires
  both a working template editor and a pre-installed default template; the authoritative
  content of that template cannot be deferred. A minimal version of the spec must exist
  at Ph1 and may evolve afterward.
- The template `.xlsx` file follows the naming convention
  **`template_YYYY-MM-DD.xlsx`** (e.g., `template_2026-03-14.xlsx`). Since
  `/app/templates/` contains at most one template at a time (the previous template
  is always archived before the new one is written), no counter suffix is needed or
  used. The term `<template_name>` throughout this document refers to the full base
  filename without extension (e.g., `template_2026-03-14`).
- The companion rules module is named `<template_name>_rules.py` and resides
  in `/app/templates/` alongside the `.xlsx` file.
- The template `.xlsx` file and its companion `_rules.py` module **must always be
  updated and installed together**; they are treated as an inseparable package.
  Installing or replacing only one without the other is not permitted.
- Expected column data types in **template files** are derived from the template
  column's cell format only. In **workbook files**, the `ProjectBudgetinator` sheet
  (where types are stored explicitly) additionally provides type definitions; in case
  of conflict between the sheet definition and the cell format, the
  `ProjectBudgetinator` sheet definition takes precedence. Template files do not
  contain a `ProjectBudgetinator` sheet (see QX.1 resolution and §7.3).

### 2.2a — Matching File Open
File open operations use a **file picker restricted to `/app/workbooks/`**.
Opening workbooks from outside this directory is not supported; the file picker must
not allow navigation outside `/app/workbooks/`.

A file **matches** the active template if and only if:
- All sheet names are **exactly identical** (same names, same count).
- All column header names in every sheet are **exactly identical**.
- Column order in every sheet is **exactly identical**.
- Data types per column are compatible with the Python/openpyxl type system
  (string, number, date, boolean). A type mismatch is treated as a **hard block**;
  the file cannot be opened until the user corrects the file in an external tool.
  The §2.2b mismatch dialog **is** shown for type mismatches: type-mismatch details
  appear on-screen in the dialog and **are included in the JSON export** (see §2.2b).
  The hard block means there is no “proceed anyway” path — only “review” or “cancel”
  are offered, identically to structural mismatches.

When a user opens an `.xlsx` file that matches the template:
- All data is loaded without transformation.
- Automatic cross-table relationships (masks) are activated immediately.
- The user works in full edit mode with all plausibility checks active.
- **File-open structure detection**: on every file open, the application scans the
  workbook to automatically initialise the partner registry and work package count:
  - **Partner sheets** are identified by sheet names matching the pattern
    `P<number> <name>` where `<number>` is a positive integer parsed in full
    (e.g., `P1 Coordinator`, `P2 ACME`, `P10 CORP`). The detection algorithm uses
    **full-integer extraction** (regex `^P(\d+)\s`) — not string prefix matching —
    to correctly distinguish `P1` from `P10`, `P11`, etc.
  - **Work packages** are identified by column headers that are positive integers
    (`1`, `2`, `3`, …), scanning left to right. Scanning stops at the first column
    whose header is exactly `"Total"` or `"Sum"` (case-insensitive) **or** at the
    first non-integer, non-Total/Sum header encountered (e.g., `"Notes"`) — such
    headers are not skipped. **This termination-on-non-integer behaviour is
    intentional, global, and non-configurable** — it is not a per-template setting.
    WP columns must form a contiguous left-to-right integer block; any gap terminates
    the scan. Headers strictly between WP integer columns that are
    non-integer and non-Total/Sum are therefore not supported as column names at WP
    boundary positions. **WP columns must begin at column index 0 (the leftmost
    column of the sheet); non-WP metadata columns to the left of the WP region are
    not permitted. This constraint applies only to sheets that contain WP-indexed
    column groups. Partner financial sheets (`P<n> <acronym>`) are explicitly exempt:
    they contain financial model fields, not WP-numbered columns, and may have
    non-WP fields starting at column 0. Sheets that contain **no WP-indexed columns
    whatsoever** (e.g., summary, overview, or metadata-only sheets) are **fully
    exempt** from any column-index requirement — the rule does not apply to them and
    they are not scanned for WP column conformance.**
  Detection runs on every file open; results are **cached in memory for the duration
  of the file-open session** (the cache is cleared when the file is closed; opening a
  different file starts a fresh cache for that file) **and updated automatically**
  when structural changes occur mid-session (e.g., after a partner is added, the
  partner registry is updated immediately without requiring a file re-open).
  **When a new partner sheet is created mid-session (via Add Partner), it is validated
  against the active template schema at creation time — before the sheet is added to
  the workbook object or written to disk. A schema mismatch at creation time is a
  developer error, not a user error. Template conformance for new partner sheets is
  not deferred to the next file-open.**
  No user intervention is required.
- **`ProjectBudgetinator` sheet initialisation**: when a matching file is opened, the
  application checks for the presence of the hidden `ProjectBudgetinator` sheet. If
  absent, it is **created automatically** with a versioning placeholder (fields as
  defined in §11) and an **auto-baselined SHA-256 checksum** (computed from the file
  as opened, excluding the `ProjectBudgetinator` sheet per §7.3) before the file is
  presented to the user. **Note — the `ProjectBudgetinator` sheet is created and
  managed only in workbook files, not in template files.** The SHA-256 checksum field
  is separate from the template integrity checksum (§7.3) which is stored in the
  template's **dedicated hidden metadata sheet** at template packaging time (not the
  `ProjectBudgetinator` sheet — that sheet exists only in workbook files).
  **Exception to the §11 “computed on close” rule**: this initial auto-baseline is
  established at file-open time (not on close) so that the file is presented to the
  user with a valid checksum already recorded. All subsequent checksum writes follow
  the §11 on-close rule.
  If the `ProjectBudgetinator` sheet **is present but partially populated** (i.e., one
  or more fields defined in §11 are absent), the application **adds the missing fields
  with default placeholder values without modifying any existing field values**. The
  auto-baseline checksum is re-computed after any structural additions. This partial
  repair is logged at INFO level.
  **This auto-creation or auto-repair counts as a file modification. The backup
  created here is the same backup event as §8.5** — only one backup write occurs per
  file open; the auto-creation note and §8.5 both refer to that single backup.
  The backup is written **before** the `ProjectBudgetinator` sheet is auto-created,
  capturing the file exactly as received from the user (see QX.3 resolution).
  Creation is logged at INFO level and requires no user confirmation.
  **Failure mode**: if the write of the `ProjectBudgetinator` sheet itself fails (e.g.,
  disk full, openpyxl error), the file open is **aborted** — a CRITICAL error is logged
  and the user receives a blocking error dialog. The workbook is not opened. This
  failure mode applies equally to the partial-repair path.

### 2.2b — Non-Matching File Rejection
**Check order on file open** (cross-reference §11): the workbook SHA-256 checksum
check runs first. Structural validation (this section) runs only if the checksum
resolves — i.e., it passes, is re-baselined, or the user proceeds despite declining
re-baseline. This
ordering is defined in §11 and repeated here for implementor clarity.

When a user attempts to open an `.xlsx` file that **does not match** the active template:
- The file **cannot be opened**. This is a hard enforcement with no override option.
  **A file with a column type mismatch is also rejected via this §2.2b flow** (not
  a separate hard-block path): the mismatch dialog appears, and type-mismatch details
  are reported on-screen and **included** in the JSON export.
- The mismatch is clearly reported: which sheet names differ, which column headers are
  missing or unexpected, and which column order is incorrect. On-screen,
  **structural mismatches are reported first** (sheet names, column headers, column
  order), followed by any **type-mismatch errors**.
- The user may only: (a) review the mismatch report, or (b) cancel.
  **"Review" closes the dialog after the user has read the mismatch report; no
  additional panel, drill-down, or export is opened by pressing Review. The dialog
  itself is the review.** The JSON export is a separate optional action (see below).
- The application shall offer to **export the mismatch report as a JSON file**.
  The export covers **all mismatch categories**: structural mismatches (sheet names,
  column headers, column order) **and type-mismatch errors**. All categories
  reported on-screen are included in the JSON export.
  The export destination is controlled by a user setting:
  - *Always save to default location* — saved to `/app/logs/rejected_files_reports/`
    (no prompt).
  - *Always ask* (file save dialog shown each time — this is the default). When the
    file-save dialog opens it is pre-seeded with the **last-used save path for
    mismatch reports** as the default location. If no previous mismatch-report
    export path exists (first use), the dialog defaults to
    `/app/logs/rejected_files_reports/`.
  The setting is configurable in the application preferences
  (config key: `"mismatch_export_mode"` in `user.config.json` — see §9.2;
  configurable via `Preferences → General`).
- No partial import, column mapping, or data coercion is offered or permitted.
- The user must resolve the mismatch externally before the file can be used.

### 2.3 — Partner & Work Package Data Model
The field schema for partner records (financial fields, cell mappings, subcontractor
entries) and work package records is externalised to the dedicated specification file
**`docs/specs/partner_wp_schema.json`**.

This file is the **authoritative source** for field names, data types, cell addresses
(e.g., `"D2:E2"`), validation rules, and any fields marked as formula-pending
(`// TODO`). The JSON format enables rapid schema iteration **without modifying this
constitution**. Any change to partner or work package field definitions must be made
in that file and cross-referenced in the relevant feature branch commit.
**`docs/specs/partner_wp_schema.json` does not yet exist and is a required Ph1
deliverable. It is not present anywhere in the repository as a stub or placeholder.**
It must be created and populated before the Ph1 gate.

Rules invariant to schema revisions:
- Work packages are designated **WP1…WPn**, where **n is always 1-based and
  contiguous**. After any deletion, **all remaining WP numbers are renumbered
  sequentially from 1 upward** to close the gap (e.g., deleting WP3 from {1,2,3,4}
  produces {1,2,3} — old WP4 becomes new WP3). Gaps in WP numbering are never
  permitted; the WP set is always `{1, 2, …, n}` after any operation.
  Deleting a work package that carries a
  non-null, non-zero value for any partner triggers a **confirmable warning dialog**
  (not a hard block) before commit: the user reviews the list of affected partners
  and their non-zero values, then chooses to **Proceed** or **Cancel**.
- **P1 (Coordinator)** is the sole project coordinator; it cannot be deleted and is
  always unique. No new partner may claim partner number 1. P1 has no sub-variants
  (no “P1 assistant” or similar); there is exactly one coordinator per workbook.
  **P1’s partner number is immutable and P1 cannot be deleted, but its descriptive
  and financial fields may be edited via the standard Edit Partner flow.**
- Worksheet name format: `P<number> <acronym>` (e.g., `P2 ACME`).
- All partner operations (**Add / Edit / Delete**) require a **Commit / Cancel**
  confirmation dialog.
- **Edit Partner dialog UX**: all fields are available for editing. The currently
  saved value is displayed directly to the left of each input field, allowing the
  user to compare the existing value against the new entry before committing.
- **Partner number + acronym entry**: the partner number and acronym are entered as a
  **single combined field** in the format `P<number> <acronym>` (e.g., `P2 ACME`).
  Splitting into two separate fields is not permitted.
- **Existing-partner collision dialog**: if the partner number entered already belongs
  to an existing partner, a dialog appears:
  *"Partner already exists — would you like to Edit/Review this partner, or add a
  different new partner?"*
  - **Edit/Review**: the partner's worksheet is opened in edit mode.
  - **Add a different new partner**: a new dialog lists all current partners with a
    field for the new partner entry. The user returns to step 1 of the Add Partner flow.

#### Work Package Operations

Work packages are designated **WP1…WPn** (e.g., WP1 for Work Package 1). All work
package count changes propagate to all partner sheets. The canonical dialog flows for
these operations are also specified in §9.3.
**WP number discoverability**: Add/Edit/Delete WP dialogs must **pre-populate with the
currently active WP numbers**. Expecting users to recall WP numbers from context is
not acceptable UX. The dialogs are the sole mechanism for surfacing the current WP
list; no separate sidebar or status-bar WP listing is required.

**Add Work Package**: a dialog shows the current WP count and a **“Change to”** field.
The dialog also displays a table of all partners with the new WP value column pre-filled
with `0` for every partner; the user may overwrite any value before committing.
Newly added WP fields have `0` written upon creation; the user may then overwrite any
value in this table before committing. **If the value entered equals the current WP
count, the dialog closes with no changes applied (no-op). No feedback is shown;
the dialog dismisses silently.**
**Values of `0` or below in the **"Change to"** field are rejected with a
**hard-block validation error**; the Delete Work Package flow does not apply for
such values.**
**Workbook WP invariant**: a workbook must contain at least one Work Package at all
times. The hard-block on values ≤ 0 enforces this: you cannot reduce the WP count to
zero via the Change-to field. A template with zero WPs would also violate this
invariant; every template must contain at least one WP (typically WP1).
**Commit / Cancel** buttons. On commit, **all new WP columns** (every WP from
current count + 1 up to and including the target count) are **added simultaneously
to all partner sheets** in a single atomic operation with a single undo entry. Each
new WP column is filled with the entered values (defaulting to `0` where not
overridden by the user). The **"Change to"** field is a **target WP count**, not a
number of WPs to add; every WP missing between the current count and the target is
created in the same commit.
If the value entered in the **"Change to"** field is **lower** than the current WP count,
the operation is treated as a deletion of the excess WPs (**highest-numbered first**;
e.g., reducing from 5 to 3 removes WP5 then WP4); the confirmable warning dialog
from the Delete Work Package flow applies (showing affected partners and their non-zero
values) before the operation is committed. The dialog label changes to indicate that WPs
are being removed.

**Delete Work Package**: a dialog prompts the user to enter the WP number(s) to delete
(e.g., `WP1`, `WP3`). If any partner has a **non-null, non-zero value** in a targeted
WP, a **confirmable warning dialog** (not a hard block) shows all affected partners and
their non-zero values; the user may choose **Proceed** or **Cancel**.
**Commit / Cancel** buttons. The complete Delete WP dialog flow — including the **Back**
button presented at step 2 — is defined in §9.3.

> **Note**: §2.3 provides a structural summary of all Work Package operations.
> For the complete canonical interaction sequences (including all Back/Cancel paths),
> see §9.3, which is the definitive specification.

**Edit Work Package**: allows editing of one or more WPs for one or more partners
simultaneously. The user selects multiple partners and one or more already-established
WPs (all WPs are selectable for editing, regardless of whether their current values
are zero or non-zero).
Changes from zero to non-zero in a new WP are made immediately at Add Work Package time
via the pre-fill table.
**Commit / Cancel** buttons.

---

## 3. Governing Principles

### P-1 · Simplicity Over Featurism
The application is for users with standard office IT skills.
A **guided onboarding flow** is provided for first-time users. Onboarding is triggered
**once per user account**, detected by `"onboarding_complete": false` in the user's
own `user.config.json`. Each user account has its own isolated `user.config.json`;
configs are not shared between users (see §8.3). Upon completion, the key is set to `true`. Existing users
may re-trigger onboarding from the application settings at any time (which resets the
key to `false`).
After completing onboarding, all features must be usable without further training.
Every feature must pass the question: *"Can a regular office user operate this after
completing the onboarding flow?"*  
If the answer is no, the design must be simplified before the feature ships.

> **OPEN_ITEMS** — The content of the onboarding flow (screens, steps, information
> presented, user actions required) is not yet defined. An OPEN_ITEM must be created
> in `docs/OPEN_ITEMS.md` to capture the onboarding specification. **The onboarding
> OPEN_ITEM must be completed before beta testing begins; it is not a Ph1 gate
> requirement but is required for any user-facing release.**

### P-2 · No Silent Changes
No data value shall be altered, transformed, or discarded without explicit user awareness.
Every automatic propagation (mask update) must be visually traceable.
Rounding and display precision for computed values are **defined per mask (per target cell)**
in the template package; there is no global rounding policy. **Per-cell rounding and
display precision are defined in `_rules.py` as part of each mask’s metadata** (the
`.xlsx` file does not store precision); for example:
`Mask("Sheet1!C12", formula="...", precision=2)`.
**Default display precision for numeric values in UI table cells is 2 decimal places**
(e.g., `1500.00`) with no thousands separator by default, unless the mask for that cell
specifies otherwise. **This 2-decimal default applies to all numeric input cells that
are not targets of a mask**, ensuring consistent display precision across the UI.

### P-3 · Template as Contract
The template package is the single source of truth for **structure, formulas, masks,
validation rules, and plausibility checks**. The architecture is:
- The application presents a **mask UI** where the user edits designated **input cells**.
- The template `.xlsx` file contains **Excel formulas in non-input (derived) cells**
  that compute values from the user’s input cells (e.g., budget totals, cross-table
  lookups). These formula strings are stored in the template `.xlsx`.
- The **Python mask engine** reads these formula strings from the template and uses
  them as the basis for in-app propagation during editing. These are **not two
  separate parallel systems**: the `_rules.py` module defines the mask dependency
  graph (which cells affect which other cells and in what direction), while the
  formula strings stored in the `.xlsx` template define the computation performed
  when a mask fires. The mask engine derives its computation logic from those formula
  strings. Together they form a single unified mask architecture.
  **Template coherence rule**: if `_rules.py` declares a mask dependency that is
  not reflected in the corresponding Excel formula in the `.xlsx`, this is treated
  as a **template integrity error**. "Reflected" means the Excel formula in the
  `.xlsx` cell **references the same dependency cell(s)** that `_rules.py` declares
  for the same mask. String equality between the Python expression and the Excel
  formula text is not required — only that the referenced dependency cells match. Template integrity violations are surfaced as a
  **Step 1 startup checklist failure** — not a pre-checklist crash. The startup
  checklist screen displays normally, and Step 1 is marked ❌. The user is
  presented with two options: **Reinstall bundled template** (which resets the
  installed template to the factory default) or **Quit**. No silent failure or
  pre-checklist hard crash occurs.
  **The reverse is not an error**: an Excel formula in the `.xlsx` that has no
  corresponding mask in `_rules.py` is permitted and treated as user-authored,
  non-governed logic; the mask engine ignores it.
  **Only `SUM`, `AVERAGE`, `IF` formula functions, and pure arithmetic operators
  (`+`, `-`, `*`, `/`) are evaluated in-app by the mask engine.** Pure arithmetic
  is supported because it is deterministic, local, and dependency-graph-friendly.
  **`IF` evaluator capabilities and limits**: the in-app `IF` evaluator **supports
  cell references** in all three arguments (condition, then-value, else-value) —
  e.g., `=IF(A1>B1, C1, D1)` is valid. **Nested `IF` is not supported** — an `IF`
  whose condition, then-value, or else-value is itself an `IF` expression is not
  a supported form. Template authors requiring complex conditional logic must
  decompose it into multiple flat (non-nested) `IF` rules or use helper cells to
  stage intermediate results.
  Template
  authors may extend the supported set by subclassing the formula evaluator in
  `_rules.py`; `SUM`, `AVERAGE`, and `IF` are the default built-in set guaranteed
  by the engine, not an exhaustive fixed cap. More complex functions (e.g., `VLOOKUP`,
  `COUNTIF`) are not computed in-app; the mask engine writes them as formula strings
  to the output cells on save, where they are evaluated by Excel. On save, the engine writes the correct formula strings back to the relevant
  output cells — ensuring the saved `.xlsx` remains fully functional when opened
  directly in Excel. **During active editing sessions these cells display the last
  known computed value** (i.e., the value Excel computed the last time the file was
  saved or opened). The formula string is only written to the cell on save; it is
  never shown in the in-app cell editor.
- Business logic (mask rules, validation rules, plausibility checks) is defined in
  Python and **versioned and distributed alongside the template file** as a
  `<template_name>_rules.py` companion module. When a template is shared or deployed,
  its rules travel with it.
- **`_rules.py` is fully trusted code**: the application loads and executes it without
  sandboxing, import whitelisting, or code-signing verification. Template authors and
  distributors are implicitly trusted; no security boundary exists between `_rules.py`
  and the application runtime.

### P-4 · Docker First
The application is designed to run inside a Docker container from day one.
- No dependency on a host OS (Windows/Mac/Linux) beyond the container runtime.
- All file paths are relative or configurable; no hardcoded OS-specific separators.
- Qt6 display is provided via **VNC by default**. **noVNC** (browser-based) is available
  as an alternative option configured in `docker-compose.yml`.
- The `Dockerfile` and `docker-compose.yml` are first-class project artifacts.
- Dependency version choices prioritise compatibility over recency; see P-11.

### P-5 · Replace VBA, Not Excel
The goal is not to eliminate `.xlsx` files — it is to eliminate the fragility of VBA.
The output files are valid `.xlsx` files openable in Microsoft Excel and **must contain
live Excel formulas** where cross-table relationships exist. The mask engine writes the
correct Excel formula strings to cells on save, so the file remains functionally correct
when opened in Excel without the application.

### P-6 · Distinguish Zero from Empty
An explicit user entry of `0` (zero) and an empty/blank field are semantically different
and **must never be conflated** in storage, display, or calculation. (See Section 8.)

### P-7 · Defence at the Boundary
Plausibility and validation checks fire at the point of user input, not at save time.
Invalid data never enters the internal data model.

### P-8 · GDPR Compliance
All phases shall consider the **General Data Protection Regulation (GDPR)**.
User data handling, logging, and transparency obligations are reviewed at each phase gate.

### P-9 · Semantic Versioning
The project follows `MAJOR.MINOR.PATCH` (SemVer 2.0.0).  
Version is the single source of truth defined in `src/version.py` and propagated to
`pyproject.toml`, log headers, and backup filenames via **bumpver** (`bumpver update`).

### P-10 · Human-AI Pair Development
This project is developed by Richard Noragon with AI pair-programming assistance.  
All AI-generated code is reviewed and owned by the project author.  
Placeholder / stub functions are explicitly marked with `not_implemented_yet()` using
`src/devtools.py`, never silently ignored.
**Stub failure in production**: `devtools.py` is excluded from the production Docker
image. If production code imports `devtools` directly, startup raises a hard
`ImportError` (visible, non-recoverable). If a stub is called through the §9.1
conditional-import path (where the `ImportError` is caught), calling the stub
function raises a deterministic `RuntimeError` at the moment of execution — nothing
is silently suppressed. Both failure modes are loud and non-recoverable by design.
**Ph1 gate test**: the Ph1 gate requires a test that imports every module under `src/`
inside the production Docker environment (i.e., with `devtools.py` absent) to confirm
no direct `devtools` imports survive in production code.

### P-11 · Compatibility-Aware Dependency Choices
Dependency version selections prioritise **backward compatibility** over recency when
newer versions carry non-trivial compatibility risk. This applies equally to language
runtimes, libraries, and build tools. All dependency additions and upgrades follow the
lifecycle process defined in §14.

---

## 4. Technology Stack

| Layer              | Technology                                   | Rationale                                                    |
|--------------------|----------------------------------------------|--------------------------------------------------------------|
| Language           | Python (≥ 3.8; currently written to 3.8 syntax baseline) | Replaces VBA; rich xlsx/data ecosystem; broad compatibility. **Note:** Python 3.8 is EOL; migration to a higher version is a high-priority deferred item. When the migration occurs, the syntax baseline will move accordingly to permit newer language features. **The Docker base image and `requirements.txt` must be updated together on `develop`; temporary divergence is permitted only within a feature branch during the migration.** **Migration process**: immediately after the constitution is approved, all `requirements*.txt` files are reviewed to confirm they are current; a compatibility review then determines the acceptable Python and package target versions before any migration commit is made. **As of 2026-03-18, the Python migration review remains outstanding and must be added to `docs/OPEN_ITEMS.md` immediately.** See `docs/OPEN_ITEMS.md` for the tracked migration item. **The migration review is an informational governance exercise; it is not a Ph0 gate criterion. Its completion is tracked in `docs/OPEN_ITEMS.md` and reviewed at the Ph1 gate.** |
| GUI Framework      | Qt6 via **PyQt6** (pinned)                   | Cross-platform, Docker-friendly, GPL v3 licensed             |
| xlsx Read/Write    | **openpyxl** (pinned)                        | Native xlsx; formulas evaluated in-app: `SUM`, `AVERAGE`, `IF`, and pure arithmetic operators (`+`, `-`, `*`, `/`); written as strings for Excel on save: `VLOOKUP`, `COUNTIF` and others (see P-3); no COM/Excel dependency |
| Data Model         | **pandas** (pinned)                          | Bulk data import/export and in-memory structural operations. **Not used during interactive editing, mask propagation, or file-open loading** (all file-open reading uses `openpyxl` directly). `pandas` is used for bulk structural operations such as mismatch report generation and comparison log preparation. The mask engine maintains its own internal in-memory structure for deterministic editing, dependency tracking, and cascade evaluation (see §5.1). **Ph1 restriction**: in Phase 1, `pandas` usage is limited exclusively to mismatch report generation and comparison log preparation. No other Ph1 code path may import or use `pandas`. |
| Container          | **Docker** (≥ Engine 23.0) + **Compose V2** (≥ 2.17) | Platform-independent deployment                    |
| Type Checking      | **mypy** (`strict = True` in `mypy.ini`)     | Catch type errors before runtime; full strict preset required |
| Code Style         | **black** + **isort**                        | Consistent, auto-formatted code                              |
| Lint / Quality     | **pylint** + **flake8**                      | Enforce code quality rules                                   |
| Security Scan      | **bandit**                                   | OWASP-aligned static security analysis                       |
| Testing            | **pytest** + `pytest-cov`                    | Automated unit and integration tests                         |
| Logging            | Python `logging` (structured, **JSON format from day one**) | Structured JSON logs for diagnostics and audit trail      |
| Database           | **MySQL** 8.4.3                              | Introduced in Phase 2 for workbook metadata and audit persistence; replaces in-memory-only model. Python MySQL driver selection is determined during Ph2 development and documented in the Ph2 feature branch (see `docs/OPEN_ITEMS.md`). **When the driver is selected, the §4 Technology Stack table must be updated first (the constitutional update is a prerequisite), then the driver is added to `requirements.txt` as a runtime dependency.** |
| Build / Packaging  | **PyInstaller** 6.14.1 + **Briefcase** 0.3.23 | Development-phase desktop packaging tools; scope and continued use reviewed at each phase gate. Pinned in `requirements-build.txt` (separate from `requirements-dev.txt`). **Not installed inside the Docker container** (excluded via two-layer enforcement: (1) absent from `requirements.txt` so `pip install -r requirements.txt` never installs them, and (2) the `.dockerignore` layer excludes `dist/`, `build/`, and `.spec` files from the Docker build context, preventing build-artifact contamination of the image).** Until `requirements-build.txt` is created (Ph1 deliverable), these versions are **effectively untracked**; they must not be used until that file exists. **Enforcement is currently a developer-honor rule; no automated CI check is in place until `requirements-build.txt` is created and CI is updated.** |

> **Distribution**: This application is for **private/internal use only**. PyQt6 GPL v3
> licensing is acceptable for this distribution scope.

---

## 5. Architecture Overview

```
ProjectBudgetinator/
├── src/
│   ├── main.py                  # Application entry point
│   ├── version.py               # Single source of truth for version
│   ├── devtools.py              # Dev/debug helpers (stubs, notices)
│   ├── core/
│   │   ├── template.py          # Template schema definition & validation
│   │   ├── workbook.py          # Open/save/import xlsx; sole owner of in-memory state
│   │   ├── mask_engine.py       # Cross-table propagation rules; writes Excel formulas on save
│   │   └── error.py             # QApplication.notify override (App subclass); sys.excepthook; crash dialog (§6.5)
│   ├── gui/                     # PyQt6 / Qt6 views and dialogs
│   │   ├── main_window.py
│   │   ├── template_editor.py
│   │   └── table_view.py        # Editable table widget
│   ├── validation/
│   │   ├── schema_validator.py  # Template conformance checks
│   │   ├── input_validator.py   # Field-level plausibility checks
│   │   └── rules.py             # Business validation rules (configurable)
│   ├── services/
│   │   ├── backup_service.py    # Versioned backup management (all file writes via centralized_file_operations)
│   │   └── (export_service.py, reporting_service.py — **must be ABSENT until the implementing phase begins**; do not create stubs or placeholder files for these modules)
│   ├── db/                      # Database access layer (Ph2+ deliverable); **placeholder files created in Ph1** to match the tree structure
│   │   ├── __init__.py          # Ph1 placeholder (empty)
│   │   ├── connection.py        # Ph1 stub; MySQL connection management and pooling (Ph2 implementation). **Ph1 stub behaviour: every public method raises `NotImplementedError` directly — not via `devtools.py`, not by returning `None` silently.**
│   │   ├── schema.py            # Ph1 stub; schema definitions and migration helpers (Ph2 implementation). **Ph1 stub behaviour: every public method raises `NotImplementedError` directly.**
│   │   └── audit_repository.py  # Ph1 stub; writes file open/save/close records to MySQL (Ph2 implementation). **Ph1 stub behaviour: every public method raises `NotImplementedError` directly.**
│   ├── auth/                    # User identification (startup username prompt; MFA collection UI is a stub/placeholder in Ph1 — full MFA must be implemented before the Beta/Ph2 gate; see §10)
│   │   └── __init__.py          # Startup username prompt (Ph1: active); MFA collection UI (Ph1: stub/placeholder — must be fully functional before Ph2 gate; see §10). **Exposes a stable placement-agnostic MFA entry point (e.g., `perform_mfa_if_enabled()`); callers decide placement, the module does not encode ordering.** **Ph1 stub runtime behaviour**: `perform_mfa_if_enabled()` inspects `mfa_secret` for the account; if `null` — returns success immediately; if non-null — returns success (no-op). The stub **never raises `NotImplementedError`**.
│   ├── config/                  # Application-level config management code (runtime data files are in top-level config/ volume mount)
│   │   ├── config_reader.py     # Reads and deserialises config JSON files (Ph1 deliverable)
│   │   ├── config_writer.py     # Writes config changes atomically (Ph1 deliverable)
│   │   └── defaults.py          # Default values for all config keys; source of truth for first-run defaults (Ph1 deliverable)
│   ├── exceptions/              # Application-specific typed exception hierarchy (all app exception classes live here)
│   │   ├── __init__.py          # Re-exports all exception classes for canonical short-form import: `from src.exceptions import WorkbookError`. **All application code must use this short form; the deep path `from src.exceptions.exceptions import …` is not canonical.**
│   │   └── exceptions.py        # Single module containing all 9 exception classes; **do not import directly** — always use the canonical short-form via the package: `from src.exceptions import WorkbookError` (the deep path `from src.exceptions.exceptions import …` is not canonical)
│   └── utils/                   # Helpers: path validation, strings, logging. **"Security validation" in this context means path validation (ensuring file paths are within allowed directories) — no separate `security.py` module is required or expected.**
│       ├── centralized_file_operations.py  # THE canonical module for all file I/O
│       ├── logging_config.py    # Logging initialisation (JSON handlers, format)
│       └── strings.py           # All user-visible string constants; no hardcoded UI text elsewhere
├── tests/
├── scripts/
│   └── init.py                  # First-run CLI setup: create admin/dev accounts, host dirs, permissions
├── config/                      # Runtime config files (Docker volume /app/config maps HERE, not src/config)
├── runtime/                     # Transient runtime state (host-mounted as /app/runtime; wiped on container restart)
│   └── instances/               # Per-instance registration files (UUID + startup timestamp)
├── docs/
│   └── CONSTITUTION.md          # This document
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── mypy.ini
```

The architecture tree lists **key files only**; not every file (e.g., `__init__.py`) is
enumerated. `devtools.py` is **excluded from the production Docker image** via
`.dockerignore`. The `tests/` directory mirrors the `src/` package structure
(e.g., `tests/core/test_workbook.py`, `tests/validation/test_rules.py`).

### 5.1 Mask Engine (Cross-Table Propagation)
The `mask_engine` is the core differentiator from plain Excel editing:
- A **mask** is a named rule: "when table A, column X changes, recompute table B, column Y".
- Masks are defined in Python, versioned in code, not in Excel cell formulas.
- The engine fires synchronously when the user **commits** a cell edit: **Tab key**,
  **Enter key**, **arrow key** (any directional navigation key: Up/Down/Left/Right),
  or **mouse focus change** (clicking away from the active cell
  **within the application** — focus loss to an external window does **not** trigger
  the mask engine).
  Pressing **Escape** cancels the in-progress edit: the cell value is restored to its
  pre-edit state and the mask engine does **not** fire. Clicking a **toolbar button**
  while a cell edit is in progress is also treated as a **cancellation** (equivalent
  to Escape): the cell value is restored to its pre-edit state and the mask engine
  does **not** fire. **Exception: the Save toolbar button and Ctrl+S implicitly
  commit the in-progress cell edit before performing the save operation; they are
  exempt from the “toolbar = cancel” rule.**
- The mask engine fires **only on UI-committed cell edits**. Programmatic changes
  (e.g., bulk data import, init scripts, internal initialisation) do **not** trigger
  the mask engine; **such callers must invoke `mask_engine.validate_consistency()`
  after making changes — failure to do so is a runtime error.**
  **Call contract**: `validate_consistency()` is called exclusively by `workbook.py`
  after any programmatic data change; no other caller may invoke it directly.
  `workbook.py` is the single authoritative coordinator. Application code that needs
  consistency validation must do so by delegating through `workbook.py`, not by
  calling `validate_consistency()` directly. `validate_consistency()`
  checks runtime data invariants only: **type conformance** (values in mask-target
  cells match declared types), **sum constraints** (totals match their component
  cells), and **cross-field rules** (inter-cell consistency constraints as declared
  in `_rules.py`). It does **not** repeat startup checks (circular-dependency
  detection, cascade-depth evaluation — those run once at startup and are not
  re-triggered by `validate_consistency()`). It raises `MaskEngineError` if any
  data invariant is violated.
  An application-internal dialog appearing (e.g., a validation warning popup) does
  **not** count as a user-initiated focus change and does **not** fire the mask engine.
  Clicking a **different sheet tab** within the application counts as a focus change
  and fires the mask engine (commits the current cell edit).
- On save, the mask engine writes **only changed formula strings** to cells. Formula
  re-writing is not performed for cells whose computed value is unchanged since the
  last save (idempotency: unnecessary writes are skipped).
- Circular dependencies between masks are detected at startup and cause a hard error.
  **The startup circular-dependency check (and cascade-depth check) is routed through
  `workbook.py`**: the startup checklist calls `workbook.py`, which exposes a
  dedicated startup-validation entry point that can be invoked before any user
  workbook is open. No code path may call the mask engine’s dependency validator
  directly at startup; all callers must go via `workbook.py`. This preserves the
  single-coordinator contract during both runtime and startup phases.
- Every mask execution is logged at DEBUG level for traceability.
- Masks may **cascade** (Mask 1 fires → Table B updated → Mask 2 fires → Table C
  updated). The full cascade chain is logged and undoable as a **single atomic unit**.
  Circular cascade detection covers transitive dependencies.
  **Mid-cascade failure**: if a `MaskEngineError` is raised at any point during a
  cascade chain, the engine performs a **full cascade rollback** — all cell changes
  already applied within that cascade are reversed, **including the original
  triggering user edit**. The rollback is atomic: there is no intermediate state
  where the user’s edit remains but the cascade is undone. The cascade is
  all-or-nothing; partial cascade commits are not permitted.
- A **cascade depth limit** is enforced. The startup check evaluates the actual mask
  dependency graph against the user-configured `cascade_depth_limit` loaded from
  `user.config.json`. The engine computes the maximum chain depth at startup and
  compares it to the configured limit; if exceeded, startup fails alongside circular
  dependency checks. This is not a static analysis independent of configuration — it
  is a **configuration-aware validation step**. The limit is stored in `user.config.json`
  under the key **`"cascade_depth_limit"`**, with a **default of 5** and a user-adjustable
  **maximum of 100**. Any value above 100 found in the config file triggers a
  **user-visible warning** and is silently capped at 100 on load. Any value above
  **49** triggers an additional advisory warning that high cascade depth values may
  cause performance and stability issues. (This matches the behaviour of the undo
  stack depth cap — both use the same cap value and the same warning threshold.)
- **Masks are template-level only**: masks apply globally to every workbook built
  from a given template. Individual workbook files cannot carry per-workbook mask
  overrides. Any mask change requires a new template version.
- **Mask computation baseline and manual override rule**: the mask engine's reference
  baseline for field values is the **file-open state** — the values loaded from disk
  when the file was opened. A direct user edit to a cell that is also a mask target
  constitutes a **manual override**. Manual overrides **always win**: the mask engine
  never overwrites a cell that the user has directly edited during the current session,
  even if a mask nominally targets that cell. **Manual override flags persist across
  sessions**: they are not cleared when the file is saved or closed. A cell that the
  user has manually overridden remains protected from mask writes until the user
  explicitly changes that cell or clears the override via a dedicated UI action
  (exposed as a cell-level context-menu option or equivalent). Manual overrides are preserved on save.

> **Implementation note — undo via Command Pattern:** Each committed user edit
> creates an `EditCommand` containing: `cell_ref`, `old_value`, `new_value`, and a
> `cascade_snapshot` (list of `(cell_ref, old_value, new_value)` for every
> downstream mask-triggered change). **Ctrl+Z** pops the `EditCommand` from the undo
> stack and restores all values from the snapshot **directly** — the mask engine does
> NOT re-fire on undo. The restored state is pushed to a redo stack as a `RedoCommand`
> for Ctrl+Y support.

---

## 6. Development Workflow

### 6.1 Branch Strategy
- `master` — stable, phase-gate reviewed, tagged releases only.
- `develop` — integration branch; all feature branches merge here.
- `feature/<name>` — individual features or fixes.
- **No direct commits to `master` or `develop`.** All merges to either branch require
  at least **AI-assisted self-review** using a checklist (checklist defined in
  OPEN_ITEMS and reviewed at Ph1 gate). All changes must enter `develop` through
  feature branches and **merge requests** only; a commit directly to `develop` is a
  **prohibited action** (same rule as `master`). **"Merge request" in this section
  means any `git merge` of a feature branch into `develop`; no formal code review
  platform, separate review artifact, or peer approval is required. The self-review
  checklist (§6.7) constitutes the review.**
  The §6.7 checklist is **currently in use and binding** for all reviews including
  pre-Ph1.
- **`develop → master` merge gate**: merging `develop` into `master` requires all
  three of the following:
  (a) `python run_static_analysis.py --phase-gate` completes clean (zero errors;
  Bandit MEDIUM resolved);
  (b) test coverage ≥ 80% branch coverage;
  (c) the merge commit is tagged with the full SemVer + pre-release label
  (e.g., `v0.1.0-alpha.1`).
  These three conditions are noted in the merge commit message body. For condition (a),
  “clean” means: zero errors (mypy, flake8, bandit HIGH) **and** `pylint` **score
  ≥ 9.0/10** — the same definition as §6.3.

### 6.2 Phase Gate Reviews
At the completion of each Phase:
1. All Phase objectives are re-evaluated against actual outcomes.
2. Static analysis suite must pass clean: **zero errors** and **pylint score ≥ 9.0/10**.
3. Test coverage target is met (minimum **80% branch coverage** across the **entire
   codebase** at that point, starting from **Ph1**).
4. `CONSTITUTION.md` is reviewed; any required updates are ratified.
5. `master` is tagged with the full version **including any pre-release suffix**, using
   the format `v<MAJOR>.<MINOR>.<PATCH>[-pre-release]` (e.g., `v0.1.0-alpha.1` for a
   pre-release phase gate; `v0.1.0` for a stable release).

### 6.3 Static Analysis
All code must pass before a phase-gate commit:
```
python run_static_analysis.py               # standard development run
python run_static_analysis.py --phase-gate  # phase-gate mode (MEDIUM blocking)
```
"Clean" means: **zero errors** (mypy, flake8, bandit HIGH) and **pylint score ≥ 9.0/10**.
At **phase gates**, Bandit MEDIUM findings are additionally blocking (must be resolved
before the gate passes). During active development, MEDIUM findings are advisory only.
**Between phase gates**, on the `develop` branch, the pylint ≥ 9.0 standard is a **strong
expectation**; failing to meet it does not hard-block a `develop` merge but must be
noted and resolved before the next phase gate. The hard requirement at gates is strict;
between gates it is a quality target, not a binary pass/fail.
**The `--phase-gate` flag activates phase-gate mode**, making Bandit MEDIUM findings
blocking and returning a non-zero exit code if any MEDIUM findings exist.
The standard development run (no flag) does not block on MEDIUM.
This two-level enforcement is implemented in `run_static_analysis.py`.
No suppressions (`# noqa`, `# type: ignore`, `# pylint: disable`) without an inline comment explaining why.
This rule is binding from **Ph0** onwards (not only at Ph1). It is enforced through
**code review** rather than automated tooling. §6.3 defines the governance requirement;
reviewers ensure compliance. Static analysis tools enforce only the underlying linting
rules.

### 6.4 Code Style Rules
- Line length: **88 characters** (Black default; configured in `[tool.black]` in `pyproject.toml`).
- All classes and callables (public and private, including `__init__`, `@property`,
  `@staticmethod`, and `@classmethod` methods): **Google-style docstrings**. This
  applies to the **entire codebase** including: test functions in `tests/`,
  `scripts/init.py`, Qt boilerplate subclasses, and any other module; all existing
  code must conform before the Ph1 gate and must be maintained going forward.
  **Module-level constants** (`__all__`, `__version__`, and similar) do **not**
  require docstrings.
- All function signatures: **full type annotations** (mypy strict).
- Imports: grouped by isort (`stdlib → third-party → local`).
- F-strings are **always permitted**, including in log messages and all other code.
- **Usage examples**: complex functionality (non-trivial APIs, mask rules, validation
  rules) must include usage examples in docstrings — at minimum one minimal case and
  one advanced case. **"Complex" for this purpose means**: any public API in the
  mask, validation, config, error, or template subsystems; any function or method
  that cannot be described in one simple sentence; or any function whose misuse could
  silently corrupt data or bypass security. Developer judgement applies for trivially
  obvious helpers that cannot be misused.
- **Documentation update rule**: updating documentation is a **mandatory step** in the
  development process. Any code change that affects public API behaviour, parameters,
  or return values must include a corresponding documentation update in the **same
  commit**.

### 6.5 Error Handling
- Use the typed exception hierarchy in `src/exceptions/`. **Minimum required exception
  classes** (all must be defined before the Ph1 gate):
  ```
  ProjectBudgetinatorError        # Base — all application exceptions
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
- Never use bare `except:` or `except Exception:` — **handlers must either log and
  re-raise, or log and terminate the application**. Silent swallowing (logging
  without re-raise or application termination) is not permitted.
  **There are two handler layers, both of which always terminate the application:**
  - **`src/core/error.py`** — overrides `QApplication.notify` to catch unhandled
    exceptions inside the Qt event loop, preventing Qt from silently swallowing them.
    Presents the crash dialog and terminates.
  - **`main.py`** — top-level crash handler for exceptions outside the Qt event loop
    (initialization, shutdown, background threads). Presents the same crash dialog
    and terminates.
  **Exception handlers inside background threads are not terminal handlers**: they
  are governed by the log+re-raise rule ("other handlers" in §6.5). Background
  thread code must not show crash dialogs or call application exit directly; it must
  log and re-raise so the exception propagates to the main thread, where the
  `main.py` terminal handler intercepts it and performs the crash dialog + exit.
  Both layers use the pattern: structured log at CRITICAL + user-facing crash dialog
  + clean application exit. Neither re-raises. Both terminate the application because
  any uncaught exception leaves the engine or UI in an undefined state.
  **Terminal exception handlers in `core/error.py` and `main.py` must use
  `except BaseException:` (not `except Exception:`) to ensure complete capture of all
  fatal conditions, including `KeyboardInterrupt`, `SystemExit`, and fatal interpreter
  errors.**
  These two terminal handler layers are the **only permitted exceptions** to the
  log+re-raise rule in §6.5. All other exception handlers inside the application
  must log and re-raise.
- **Qt signal/slot exception handling**: Qt typically silences Python exceptions raised
  inside signal/slot handlers. To prevent silent failures, a **global `QApplication.notify`
  override** is implemented in `src/core/error.py`. A custom `App` subclass (also in
  `src/core/error.py`) overrides `notify()` so that any unhandled exception in a
  Qt signal/slot is logged at CRITICAL level and surfaced via the crash dialog.
  `sys.excepthook` is installed by `main.py` as the top-level crash handler for
  non-Qt exceptions; the `QApplication.notify` override (layer 1) and `sys.excepthook`
  (layer 2, installed in `main.py`) are therefore the same two terminal handler
  layers described above — there is no third separate handler. This centralised
  mechanism is the **sole approved pattern** for application-level Qt exception handling.
- User-facing errors: dialog with plain-language message + **short reference code** for
  logs (format: `ERR-NNNN`, minimum 4 digits zero-padded, e.g., `ERR-0001`). Codes
  above `ERR-9999` use 5 or more digits without truncation (e.g., `ERR-10000`).
  All `ERR-NNNN` codes must be
  registered in `docs/error_codes.md`; assigning a code without registering it is
  not permitted. The code range starts at **`ERR-0001`** and is open-ended (no upper
  limit). **`docs/error_codes.md` is a required deliverable for the Ph1 gate** (§12).
  **Minimum required fields for each entry in `docs/error_codes.md`**:
  - `code` — the `ERR-NNNN` code
  - `description` — a developer-facing explanation of the error
  - `trigger_condition` — what causes this error to be raised
  - `user_facing_message` — the exact or template text shown to the user
  - `severity` — one of `INFO`, `WARNING`, `ERROR`, `CRITICAL` (matching Python logging)
- Developer-facing errors: full traceback in DEBUG log.

**Log levels** used throughout the application (standard Python `logging` hierarchy):

| Level      | Use                                                                                        |
|------------|--------------------------------------------------------------------------------------------|
| `DEBUG`    | Detailed diagnostic information; used during development and when debugging edge cases.    |
| `INFO`     | General events in the program flow (e.g., "Data import started", "5 files processed").    |
| `WARNING`  | Unexpected but not harmful (e.g., deprecated API usage, missing optional config file).     |
| `ERROR`    | A problem that prevented part of the program from functioning (e.g., file not found).      |
| `CRITICAL` | Severe issues causing the entire application to fail or exit (e.g., corruption detected).  |

**System log filename format**: `YYYY-MM-DD-<username>.log` (e.g., `2026-03-13-admin.log`).
System log files are written to `logs/system/`. One log file is created **per user per
day**; the file contains **JSON Lines** (JSONL) — one JSON object per line, each
containing a `"level"` field (DEBUG, INFO, WARNING, ERROR, or CRITICAL) plus
timestamp, message, and contextual fields. **The `.log` file extension is deliberate**:
the content is JSONL but the `.log` extension maintains compatibility with standard log
tooling that expects this extension (log rotators, log viewers, OS-level log handling).
A `.jsonl` extension is not used. The **"JSON array" format applies only
to archived/exported (final/archival) log files**; the live file is never a
wrapping JSON array and no streaming-bracket rewrite occurs at archive time. **"Level-based sections" refers to logical
sections created by log-viewer tooling**, not physical segmentation in the file. The
filename prefix uses the date of the file's **first entry**; all subsequent writes —
including writes past midnight — are appended to the same file (the date does not
roll over mid-session).
**Log file archive policy**: a system log file is archived to `logs/system/archive/`
when its total entry count **first exceeds 50** (i.e., at the start of the entry that
would make it the 51st). **Archive-then-write ordering**: before writing the 51st
entry, the application (1) archives the current log file to `logs/system/archive/`,
then (2) creates a new active log file, then (3) writes the 51st entry as the first
entry in the new file. The archiving step must complete successfully before the new
file is created; partial state (archive written but no new file yet) is resolved by
starting a new file on the next write attempt. Archive files accumulate and the user may trigger a
**Log Cleanup** from `Preferences → System → Cleanup` to selectively delete archived
log files (the current active log file is never deleted by cleanup). This policy
matches the user-action journal archive behaviour (§8.3).
The **`YYYY-MM-DD-system.log` file** (using `system` as the username token for
pre-authentication heal events — §8.4) follows the **same 50-entry archive policy**
as per-user log files; archived to `logs/system/archive/`.
When multiple application instances run concurrently, each instance writes to the same
per-user date log file and identifies itself in each log entry (e.g., `"instance": "1st"`,
`"instance": "2nd"`, etc.). **File locking (using the same mechanism as §6.6) is applied
to all log writes; the application does not rely on OS-level atomic appends.** **Instance ordinals are assigned using a file-based
registration mechanism**: each instance writes a small metadata file into
`runtime/instances/` on startup, containing its **UUID and startup timestamp**.
Ordinals are assigned by sorting these files by timestamp ascending; **UUID is the
deterministic tie-breaker** when two timestamps are identical. Startup heal (§8.4)
removes stale instance registration files. **Instance ordinals are sticky**: when a
peer instance exits, surviving instances retain their existing ordinals. Ordinals are
not renumbered on peer exit. An ordinal is released only when its owning instance
terminates; at that point it is no longer in use and the gap it leaves is permanent
for that run. Only new instances joining after a gap will receive new ordinals.
**Ordinals reset from 1 on a fresh application launch** (i.e., when all instances of
the previous run have exited and no instance registration files remain). Ordinals
have no cross-run persistence; the first instance of each new run always receives
ordinal 1. A registration file is considered **stale**
if **both** conditions are met: (a) its `instance_uuid` does not appear in any active
`.lock` file in `/app/workbooks/`; and (b) its `startup_timestamp` is older than the
current user's `lock_timeout` value (§6.6). Both conditions must hold — a running
instance that has not yet opened a workbook would match (a) alone but is not stale.
**To prevent a long-running no-workbook-open instance from being incorrectly
garbage-collected, the stale-registration rule must incorporate a heartbeat or
equivalent liveness signal** (e.g., a periodic timestamp update in the registration
file). The exact heartbeat mechanism is an OPEN_ITEM for implementation. **This
heartbeat OPEN_ITEM is not a Ph1 gate criterion; it may remain open at the Ph1
gate provided it is tracked in `docs/OPEN_ITEMS.md`.**
This avoids global counters, race conditions,
and IPC, and aligns with the project's file-based governance model.

### 6.6 File Locking
- When a workbook file is opened for editing, a `.lock` sidecar file is created.
- A second application instance detecting an existing `.lock` file presents the user
  with exactly **two options**:
  - **Abort** — do not open the file; return the user to the file picker.
  - **Save as copy** — the user selects a new filename and path **within
    `/app/workbooks/`** (the file picker is restricted to this directory, matching
    the Open dialog restriction — see §9.3); the file is saved under that new name
    and that copy is opened for editing. The original locked
    file is not modified. The copy carries no `.lock` sidecar until it is itself
    opened for editing.
  No read-only mode is offered. The locked original remains exclusively owned by
  the first instance.
- The application does **not** use socket-based single-instance enforcement;
  multiple instances may run concurrently, each subject to per-file `.lock` rules.
- The `.lock` file is a **JSON object** containing three fields: `"locked_at"` (ISO 8601
  timestamp created when the lock is acquired), `"instance_uuid"` (UUID of the locking
  application instance), and `"username"` (login username of the user who opened the
  file). PID is intentionally omitted (PIDs are not portable across crash/restart
  scenarios). Stale-lock detection compares the `"locked_at"` value against the current
  time; the OS-level file modification time is not relied upon.
- On clean exit the lock is always released. On crash, stale locks older than the
  configurable `lock_timeout` are automatically cleared at startup.
  `lock_timeout` is stored per-user in `user.config.json` (default: 30 min);
  **stale-lock detection uses the `lock_timeout` of the user running the instance
  that is performing the startup heal** — not the lock owner's timeout.
  **During pre-auth startup heal** (§8.4 — before any user has authenticated),
  **stale-lock detection always uses the system-wide default `lock_timeout` value
  (30 minutes)**, regardless of any per-user configuration.
  **If the healing user has no `user.config.json` yet, the system-wide default
  `lock_timeout` of **30 minutes** is used for stale-lock detection during that heal.**
  **Clean exit definition**: a clean exit occurs when the application's shutdown
  handler executes fully (SIGINT and SIGTERM are trapped and handled by the app).
  SIGKILL, power loss, or an unhandled exception that bypasses the shutdown handler
  constitutes a crash; the lock is not released on crash, and stale-lock detection
  applies at next startup. **Termination via the `core/error.py` or `main.py` crash
  handler is also not a clean exit**: the crash handler presents the crash dialog
  and calls application exit without executing the normal shutdown sequence. File
  locks and instance registration state may therefore remain unreleased after a
  crash-handler exit; stale-lock detection at the next startup covers this case.
  **SIGTERM/SIGINT behaviour with unsaved changes**: when SIGTERM or SIGINT is
  received and the user has **no unsaved changes**, the application releases all
  file locks, cleans up runtime state, and exits cleanly. When SIGTERM or SIGINT is
  received and the user **has unsaved changes**, the application presents a modal
  dialog asking the user whether to save, discard, or cancel shutdown. The user
  decides; the application does not auto-discard data on signal receipt.
  When startup heal detects and removes a stale `.lock` file (once implemented), the
  user is notified via **both a dialog** (presented at startup) **and a persistent
  banner** in the main window, identifying which file's lock was cleared and from
  which instance/session.
  **Current behaviour**: stale `.lock` files are silently ignored. This is a known
  gap; it must be resolved before the Beta release.

### 6.7 Code Review

#### Checklist
Before any pull-request or phase-gate merge, the reviewer (or the author during
AI-assisted self-review) must confirm all items:

- [ ] Does the code follow project standards and guidelines (§6.3, §6.4)?
- [ ] Is the code well-tested (≥ 80% branch coverage)?
- [ ] Is documentation sufficient and up-to-date (Google-style docstrings on all public symbols)?
- [ ] Are there potential security issues (Bandit HIGH = always blocking; see §10)?
- [ ] Does the pylint score meet ≥ 9.0/10 (§6.3)?
- [ ] Is the code optimised for performance within its scope?
- [ ] Are error cases properly handled per §6.5?

#### Best Practices

**Do**
- Assume competence and goodwill.
- Discuss in person (or in a dedicated session) when there is disagreement.
- Explain *why* a change is needed, not only *what* is wrong.
- Ask for the *why* when something is unclear.
- Find a conclusion to reviews rather than leaving them open indefinitely.
- Reply within a reasonable timeframe.
- Acknowledge positives explicitly, not only issues.

**Don't**
- Don't shame. Neutral, constructive language only.
- Don't use extreme or very negative language.
- Don't discourage tool or automation use.
- Don't bikeshed — avoid prolonged debate on trivial style points while substantive
  issues remain unaddressed.

### 6.8 Commit Message Standard & Pull Request Rule

#### Commit Messages — Conventional Commits 1.0.0
All commits must follow the **Conventional Commits 1.0.0** specification:

    <type>(<scope>): <short description>

    [optional body — explain the *why*, not the *what*]
    [optional footer — e.g., Refs #123  |  BREAKING CHANGE: ...]

Permitted types:

| Type       | When to use                                                      |
|------------|------------------------------------------------------------------|
| `feat`     | New feature or behaviour                                         |
| `fix`      | Bug fix                                                          |
| `docs`     | Documentation-only change                                        |
| `style`    | Formatting or whitespace — no logic change                       |
| `refactor` | Code restructure with no feature addition or bug fix             |
| `test`     | Adding or correcting tests                                       |
| `chore`    | Build scripts, dependencies, tooling, CI                         |
| `build`    | Changes to build system or compiled / packaged output            |

- **Scope**: affected module in lowercase (e.g., `mask_engine`, `gui`, `config`).
  Omit for cross-cutting changes.
- **Short description**: imperative mood, ≤ 72 characters, no trailing period.
- **Breaking changes**: append `!` after type/scope (e.g., `feat(template)!: ...`)
  and include `BREAKING CHANGE:` in the footer.

#### Pull Request & Self-Review Rule
All merges into `develop` — whether via a formal pull request or a direct branch
merge — require a **self-review using the §6.7 checklist** before the merge is
executed. The checklist confirmation must be noted in the merge commit message body
(e.g., `Reviewed: §6.7 checklist passed.`).
A local merge into `develop` is sufficient as long as the §6.7 checklist is
completed and noted in the commit message body. A GitHub PR is optional, not required.

---

## 7. Docker Environment

### 7.1 Container Requirements
- Base image: `python:3.8-slim`. **⚠️ EOL notice:** Python 3.8 reached end-of-life
  in October 2024. Migration to a supported base image (e.g., `python:3.12-slim`) is
  a HIGH PRIORITY deferred item — see OPEN_ITEMS.
- Minimum host runtime: **Docker Engine ≥ 23.0** and **Docker Compose V2 ≥ 2.17**.
- Qt6 display: the container provides **VNC by default**. **noVNC** (browser-based)
  access is available as an alternative, configured in `docker-compose.yml`.
  The specific VNC implementation (e.g., TigerVNC, x11vnc, Xvfb+x11vnc) is a
  **deferred implementation-time decision** (see OPEN_ITEMS).
  The **Ph1 Dockerfile is complete without the final VNC choice**, but must include
  a clearly defined integration point for the VNC layer so the decision can be
  dropped in without restructuring the image. **The integration point takes the form
  of a clearly labelled commented block** in the Dockerfile (e.g.,
  `# VNC INTEGRATION POINT: install and configure VNC server here`).
  No VNC packages, `ENV` variables, or multi-stage build stages are added in Ph1;
  only the placeholder comment block is required.
- No root execution inside the container; a non-root user `appuser` is used. The
  UID/GID for `appuser` is **configurable** at runtime via the `user:` field in
  `docker-compose.yml` (not hardcoded in the `Dockerfile`). **The `Dockerfile` must
  NOT create `appuser` with a fixed UID or GID at build time.** The `useradd` /
  `adduser` command in the Dockerfile must NOT specify `--uid` or `--gid`; only the
  `docker-compose.yml` `user:` field controls the UID/GID at runtime. **The default
  value in the committed `docker-compose.yml` is `"1000:1000"`**; host volume
  directories must be owned by this UID:GID (`sudo chown -R 1000:1000
  /path/to/volumes`). Override with `"${UID}:${GID}"` when the host user differs.
- Volumes:
  - `/app/workbooks` — user workbooks (host-mounted).
  - `/app/config`     — user configuration (host-mounted).
  - `/app/logs`       — application logs (host-mounted).
  - `/app/backups`    — automatic backups (host-mounted).
  - `/app/templates`  — xlsx templates (host-mounted).
  - `/app/runtime`    — transient runtime state (host-mounted; instance registration files; not backed up; wiped on container restart).

**Configuration files** — the three runtime JSON files stored in `/app/config/`:

| File                     | Purpose                                                                                            |
|--------------------------|----------------------------------------------------------------------------------------------------|
| `user.config.json`       | User preferences, themes, recent files, undo depth, highlight settings (keys defined in §9.2). **Creation paths**: (a) seed accounts (admin, dev) — config file created during system setup via `scripts/init.py`; (b) runtime-created accounts — config file created during the post-authentication initialisation step on first login. `scripts/init.py` initialises only seed accounts. **Per-user naming convention**: `user_<username>.config.json` (e.g., `user_admin.config.json`, `user_jsmith.config.json`). |
| `backup.config.json`     | Backup frequency, rotation policy, archive location. **Single shared system-wide file** (not per-user) — admin/developer sets shared backup values; individual users cannot override backup policy.                                |
| `diagnostic_<username>.config.json` | Debug mode, logging verbosity, diagnostic display options. **Per-user**, following the same naming convention as `user_<username>.config.json`. Pre-authentication heal validates schema only; user-specific values are not healed until the username is known. |
| `accounts.json`          | Argon2id-hashed user credentials. Seeded by `scripts/init.py`; read by the application on startup. **Format**: JSON array of user objects, each with: `username` (string), `role` (`"admin"` \| `"dev"` \| `"user"`), `password_hash` (Argon2id PHC string with embedded salt), `mfa_secret` (`scripts/init.py` seeds this as the literal JSON value `null` — an unencrypted placeholder; encryption to **AES-256-GCM** is applied **by the application** during first-run initialisation (not by the container entrypoint or `scripts/init.py`) using the Docker secret at `/run/secrets/mfa_encryption_key`; if the application crashes before completing first-run encryption, `mfa_secret` remains `null` — this is acceptable and the encryption is retried on the next launch; the key is never logged or written to application-managed storage (logs, config, temp) once read — the Docker secret mount at `/run/secrets/mfa_encryption_key` is the accepted and expected delivery channel), `mfa_cooldown_failures` (integer; persisted MFA failure count), `mfa_cooldown_expiry` (ISO 8601 timestamp or null; MFA cooldown expiry), `registered_email` (null until set via `scripts/init.py`), `created_at` (ISO 8601 timestamp). |

`user.config.json`, `backup.config.json`, and `diagnostic_<username>.config.json` are created
with defaults on first run (§8.4 startup heal; per-user configs are created post-authentication). `accounts.json` is pre-seeded by
`scripts/init.py` before the container starts.
**`accounts.json` access rule**: `accounts.json` must be read and written **exclusively**
through `src/config/config_reader.py` and `src/config/config_writer.py`. No direct
file I/O is permitted in `src/auth/` or any other module. This preserves the governed
config abstraction layer and prevents privileged, ungoverned code paths.

**`config/backup/`** is a sub-directory of the `/app/config/` host-mount volume.
Created **on demand** by startup heal itself when a corrupted config file is first backed up
(no contradiction — startup heal is the on-demand trigger; this sub-directory is not
created at the regular startup heal pass, only when a corruption is actually detected).
Backup filename format: `<original_filename_without_extension>_corrupted_<YYYYMMDD_HHMMSS>.json`
(e.g., `user_admin_corrupted_20260315_120000.json`). No separate Docker volume is required.

**Logs sub-directories** — stored under `/app/logs/` (Docker volume host-mounted):

| Directory                       | Purpose                                                                         |
|---------------------------------|---------------------------------------------------------------------------------|
| `logs/system/`                  | Runtime and diagnostic logs (`YYYY-MM-DD-<username>.log` — see §6.5)            |
| `logs/system/archive/`          | Archived system log files moved here when per-file entry count first exceeds 50 (§6.5) |
| `logs/user_actions/`            | User action journal files (`user_journal_<YYYYMMDD>_<username>.json` — see §8.3) |
| `logs/user_actions/archive/`    | Archived journal files moved here when session counter first exceeds 50 (§8.3)    |
| `logs/comparisons/`             | File comparison result logs (`comparison_<YYYYMMDD_HHMM>.json`)                 |
| `logs/comparisons/snapshots/`   | Per-version workbook snapshots produced during comparison                       |
| `logs/rejected_files_reports/`  | Mismatch report JSON exports for rejected files (§2.2b)                         |

`logs/comparisons/`, `logs/comparisons/snapshots/`, `logs/rejected_files_reports/`,
`logs/user_actions/archive/`, and `logs/system/archive/` are **created on first use**
(on-demand, not at startup heal). The startup heal sequence (§8.4) restores only the
core directories (`logs/system/` and `logs/user_actions/`); the on-demand directories
are created when the first operation that needs them runs.

### 7.2 Build Reproducibility
- `requirements.txt` pins exact versions (`pip freeze` output).
- `Dockerfile` includes a build-time checksum validation step covering
  all three artefacts: **base image digest**, **`requirements.txt`**, and
  **source archive**. **"Source archive" means a deterministic SHA-256 tarball of
  the `src/` directory**; the tarball is reproducible given the same source tree.
  **The source archive SHA-256 checksum is computed externally** (outside Docker,
  before `docker build`) and injected into the build via the
  `--build-arg SRC_ARCHIVE_SHA256=<value>` build argument; the `Dockerfile`
  `RUN` step receives this value and verifies it using `sha256sum -c -`.
  Committing a `.checksum` file to the repository is not the approach; the checksum
  must be passed as a build argument at invocation time.
  **The base image must be pinned by SHA-256 digest** (e.g.,
  `FROM python:3.8-slim@sha256:<digest>`) so that the same base image is guaranteed
  across rebuilds, regardless of tag mutability.
- The Docker image version tag mirrors the application SemVer tag.
- The build-time checksum validation step is a **Ph1 deliverable**; implementation
  is no longer deferred.

### 7.3 Template Integrity
Every template `.xlsx` file has a **SHA-256 checksum** computed at packaging time
and stored in a **dedicated hidden metadata sheet** named **`_TemplateMetadata`**;
the checksum value is stored in cell **A1** of that sheet. (The `_TemplateMetadata`
sheet is not the `ProjectBudgetinator` sheet —
that sheet exists only in workbook files; see §2.2a.) The checksum is computed over
the **complete file content excluding this metadata sheet** (to avoid a
circular dependency where the checksum field itself is part of the checksummed content).
On each application startup, the checksum is re-computed using the same exclusion rule
and compared against the stored value. A mismatch is treated as a **hard block**: the
template is rejected and the user is instructed to re-install a valid template.
**Absent `_TemplateMetadata` sheet**: if the `_TemplateMetadata` sheet is missing
entirely from the template file, this is treated as the same **hard block** as a
checksum mismatch. There is no "skip checksum" fallback for a missing sheet; the
template cannot load.
- A **first-run CLI setup script** (`scripts/init.py`) creates all required host
  directories, sets correct permissions, and creates admin/dev user accounts before
  Docker Compose starts. User accounts are stored in a **host-side file-based format**
  (JSON with Argon2id-hashed passwords) written into the volume that Docker Compose
  subsequently mounts. The container reads pre-seeded credentials on first start; no
  live database connection is required for initial account setup.
  Example credential record: `{"username": "admin", "password_hash": "<argon2id hash>"}`.  
  This example is abbreviated for clarity; actual records contain all required fields
  as defined in the format above.
- Template packaging (checksum computation) is a deferred implementation item
  (see OPEN_ITEMS). A **template packaging guide** documenting the workbook checksum
  cell address and packaging rules is an **OPEN_ITEM and Ph1 deliverable**
  (tracked in `docs/OPEN_ITEMS.md`). The guide must be created at
  `docs/template_packaging_guide.md` and must contain the checksum cell address
  before the Ph1 gate. **The checksum cell address (`_TemplateMetadata` sheet, cell
  `A1`) is authoritative here in CONSTITUTION.md; the template packaging guide is a
  secondary reference that must not contradict this constitution. If a discrepancy
  arises, CONSTITUTION.md governs.** The **pre-installed default template** (bundled in the Docker image)
  is the sole exception: its SHA-256 checksum is **manually computed and injected at
  Docker image build time**, so it passes the startup integrity check on first launch.
  **Known gap**: templates saved via the in-app editor before
  packaging is implemented will not carry a valid checksum; the startup integrity
  check will block them. This gap must be resolved before the Beta release.
  **Ph1 developer workaround**: during Ph1 development, the startup SHA-256 integrity
  check (startup checklist step 2) may be disabled via a developer-mode flag to allow
  developer-saved templates to load. **The developer-mode flag is the `PB_DEV_MODE=1`
  environment variable. When set, startup checklist step 2 (template SHA-256 integrity
  check) is skipped; all other startup checks remain active.** This is an explicitly
  acknowledged developer-mode bypass only; it is **not a production feature** and must
  not be present in the Beta or any subsequent release.

---

## 8. Data Integrity Rules

### 8.1 Zero vs Empty
| User Action              | Internal Representation | Excel Cell    | GUI Display  |
|--------------------------|------------------------|---------------|--------------|
| Enters `0` or `0.0`      | `0.0` (float)          | Numeric `0.0` | `"0"`        |
| Enters text / string     | `str`                  | String cell   | As-entered   |
| Enters a date            | `datetime.date`        | Date cell     | `YYYY-MM-DD` |
| Leaves field blank       | `None`                 | Empty cell    | `""`         |
| Enters invalid value     | Rejected at input      | Not written   | Error state  |

> **All numeric fields** are stored as **`float`** in the in-memory representation,
> regardless of whether they were entered as integers. This includes partner number
> identifiers and work-package number identifiers. For example: a partner `P2 ACME`
> stores the numeric identifier as `2.0`; WP column headers `1, 2, 3` are stored as
> `1.0`, `2.0`, `3.0`. The formatted display string (e.g., `P2 ACME`, `WP3`) is
> derived on-the-fly from the stored float. **On write to Excel**, partner and WP
> number identifiers are written as **`int`** (not `float`): the float-to-int
> conversion is applied at write time. The in-memory float representation is an
> internal detail; Excel cells must contain integer values for these fields.

### 8.2 Plausibility Checks
Two violation severity levels are defined:
- **Soft warning**: the user is warned but may choose to **proceed** — the value enters
  the data model as a valid-but-flagged entry. Example: a negative currency value that
  would not normally appear in the workbook.
- **Hard block**: the value is invalid and cannot enter the data model. The user must
  correct the value in the cell before the edit is committed. Example: a cell expecting
  a `WP1`-format code rejects input such as `WP!` (incorrect character).

Checks are configured in `src/validation/rules.py` and include (non-exhaustive):
- Numeric ranges (min/max per field, configurable per template column).
- Sum constraints: column totals must equal a reference cell (e.g., budget totals).
  Sum constraints allow a tolerance of **±0.01** (floating-point allowance). This
  tolerance value is a **hardcoded constant in `src/validation/rules.py`** and may
  only be changed in **developer mode** via a UI field in the **Dev Console**
  (`Tools → Dev Tools → Debug Console`); this is the **sole permitted mechanism** —
  template `_rules.py` files may not override this value. Any Dev Console change is
  **session-only** — it is not written to disk and disappears on restart. Any change
  must be written to the audit trail. **The audit trail entry is the sole record of
  non-default tolerance use; the tolerance value is not recorded in workbook metadata
  or any other persistent storage.** The **±0.01 tolerance is permanently immutable
  in production**
  (no admin override, no config key, no template override); this is intentional by design.
- Date logic: start date must not be after end date.
- Cross-field dependencies: if field A is filled, field B is required.
- Negative value warnings: negative currency values prompt user confirmation.
- Custom rules may be added per template by subclassing `BaseRule`. **`BaseRule`
  is defined in `src/validation/rules.py`**; template `_rules.py` files import it
  with a normal import: `from src.validation.rules import BaseRule`. There is no
  injection mechanism, magic loading, or `devtools.py` involvement; it is a standard
  Python import.

### 8.3 Audit Trail
Every cell-level change is recorded in the user action journal:
```
logs/user_actions/user_journal_<YYYYMMDD>_<username>.json
```
**One file per `<YYYYMMDD, username>` pair.** If the user logs in, closes the
application, and logs in again on the same calendar day, both sessions append to the
same journal file — each login starts a new session but does not create a new file.
A new file is created only when the first action of the day is recorded for that
combination of date and username. **The date in the journal filename is the date on
which the first entry is written to that file** — not the session-start time and
not any login-event timestamp. If the first user action occurs past midnight, the
filename carries that later date.

Fields for **cell-edit entries**: `timestamp`, `user`, `sheet`, `cell_address`, `old_value`, `new_value`, `mask_triggered`.
Only the user's **direct cell change** is logged as a journal entry. All cascade effects
triggered by the mask engine are described in the `mask_triggered` field of that single
entry (not as separate entries): one user action = one journal record, regardless of
cascade depth. **`mask_triggered` format**: a JSON array of objects, each with the
fields `"cell"` (string, e.g., `"Sheet1!B2"`), `"old_value"`, and `"new_value"`.
Example: `[{"cell": "Budget!D5", "old_value": 0.0, "new_value": 1500.0}]`.
An empty array `[]` means no mask cascade was triggered by this edit. Values in `old_value` and `new_value` use **native JSON types**: numbers as JSON
numbers (e.g., `1500.0`), booleans as `true`/`false`, dates as ISO 8601 strings
(e.g., `"2026-03-13"`), and text as JSON strings.

The `user` field is populated with the **login username** provided at application
startup via the **startup checklist screen**. Users without an account cannot open or edit files.
**Additional user accounts can be created by an admin from within the application.**
**Only the admin role may load (adopt) another user's configuration**; the dev role
may not impersonate or load another user's config. Loading another user's config is
a full adoption of that config (not read-only inspection); the admin's active session
config is replaced by the loaded user's config for the remainder of that session.
The planned location is a dedicated sub-panel accessible via
Preferences → Administration → User Management** (grayed out for non-admin users;
resolved in full at the Ph2 gate when the permission model is defined). **This panel
must exist in Ph1** (present but grayed out and non-functional) — it may not be
omitted entirely and deferred to Ph2. The panel becomes functional at Ph2. This is a
currently missing UI element that must be created before any multi-user workflow
is possible. **Until this UI is implemented, `scripts/init.py` is the only mechanism
for creating additional user accounts.** An **admin account** and a **dev account** are created during the
installation process.
The specific permission set distinguishing admin from dev accounts is a **deferred
item**, to be defined before the Ph2 gate. **Prior to Ph2**: menu items and UI controls
that require admin or dev privileges are **disabled and grayed out** for regular users;
no privileged action can be invoked by a regular user.

The journal file is automatically **archived when the session counter first exceeds 50**
(i.e., at the start of the 51st session) to prevent unbounded growth. The **archive
trigger archives only the current active journal file** (today's date-stamped file);
older dated journal files are not moved at archive-trigger time. A **session** is
defined as one **successful login completion**. An application launch that terminates
before login completes (e.g., a startup crash or the user cancelling at the login step)
does **not** increment the session counter. The session counter is **incremented
immediately after MFA completes successfully** (both credential verification and
second-factor verification must pass; an exit at any earlier point does not
increment the counter). Since MFA runs after all startup checklist steps pass, if
any checklist step fails before MFA is reached, the counter is not incremented
either. The session counter is persisted in the **user's own**
`user.config.json` as `"journal_session_count"` — the counter is **per-user** and
isolated across accounts. Deleting or resetting a user's `user.config.json` resets
that user's counter to zero, restarting their 50-session clock.
**Archiving** moves/renames the current journal file
to `logs/user_actions/archive/` and starts a new file. Archive files accumulate
indefinitely. The user may trigger a **Selective Cleanup** from
`Preferences → System → Cleanup`; this allows the user to choose which archived
journal files to delete individually. The current active journal file is never
deleted by cleanup.
**Journal archival failure is a CRITICAL error**: if the archive operation fails
(e.g., cannot move the file, cannot create the archive directory), startup halts
and the user is instructed to resolve the issue before the application will proceed.

When a user account is **deleted**, all existing journal entries belonging to that
account are **retained but anonymized**: the `user` field in each affected entry is
replaced with the placeholder `"[deleted]"`. The audit trail's structural integrity
is preserved while removing the link to the deleted identity.
Anonymization runs **synchronously** at deletion time and is **best-effort**:
if any journal file is missing or unreadable when anonymization is attempted,
the failure is logged at WARNING level and deletion proceeds regardless —
a missing or unreadable journal file does not block account deletion.
The account entry in `accounts.json` is **removed entirely** at deletion — no
anonymized record or placeholder is retained in `accounts.json`.
**Account deletion is available only to administrators via the Admin Console
(Preferences → Administration). `scripts/init.py` supports account creation only;
it does not support deletion.**

### 8.4 Startup Integrity & Heal

**Canonical startup sequence** (definitive order):
1. **Startup Heal** (§8.4) — repairs missing directories, config files, and stale-lock state.
2. **Startup Checklist** (§9) — displays ✅/⚠️/❌ per step; reflects the already-healed state.
3. **MFA collection** (§10) — collects and verifies the user's second authentication factor
   after the checklist passes. The `perform_mfa_if_enabled()` entry point is called here.
4. **Greeting Screen** (§9) — first-time Welcome or returning-user Welcome Back screen.
5. **Heal Recovery Summary** (§8.4, if applicable) — displayed only when heal actions
   were taken; includes corrective actions from both the pre-login heal phase and the
   post-authentication initialisation step (e.g., `user_<username>.config.json`
   creation or repair).
6. **Main Window** opens.

The startup heal sequence runs immediately **before** the startup checklist (§9)
display, ensuring the checklist reflects the already-healed state. It corrects
recoverable startup conditions automatically:

| Condition | Action |
|-----------|--------|
| Required directory missing | Created silently; logged at INFO level |
| `runtime/instances/` missing | Created silently; logged at INFO level |
| Config file missing (`backup.config.json`) | Default generated; logged at WARNING level. **Per-user configs** (`user_<username>.config.json`, `diagnostic_<username>.config.json`) **are not healed at startup** — the username is unknown during heal; per-user config is created in a **post-authentication init step** immediately after successful login (see below) |
| `accounts.json` missing | **Hard security error** — startup halts immediately; the user is instructed to restore `accounts.json` from a **Docker volume-level backup or host filesystem snapshot**. The application does not back up config files and cannot regenerate `accounts.json`. Heal does **not** regenerate `accounts.json` automatically. |
| Config file corrupted (parse error) | Original backed up to `config/backup/`; default restored |
| Legacy or deprecated items detected | Logged at WARNING; user offered an optional review dialog. **Legacy and deprecated items are defined by `config/deprecation_policy.json`**; startup heal consults this file, which is the authoritative source for deprecated config keys, minimum supported versions, and replacement mappings. **`config/deprecation_policy.json` is a Ph1 deliverable** — it must exist before the Ph1 gate (startup heal depends on it; without it, the deprecation check cannot run). |
| Stale `.lock` file found | **Not yet active** — stale locks are silently ignored; must be resolved before Beta release (§6.6) |
| Bundled template missing (first run) | Copy bundled template from the Docker image into `/app/templates/`; logged at INFO level. This copy is part of the startup heal sequence. |
| Partial archive detected in `/app/templates/archive/` | Scan the directory; delete any incomplete/partial archive entries; log at WARNING level. A **partial archive entry** is defined as any archive directory entry missing one of its required paired files: an `.xlsx` without its `_rules.py`, a `_rules.py` without its `.xlsx`, or corrupted/zero-byte files (typically the result of an incomplete write due to crash or interruption). |
| Stale instance sentinel found with no active instances | Remove the stale sentinel file from `/app/runtime/instances/`; log at WARNING level. **"Stale instance sentinel" refers to a stale instance registration file** — the small JSON metadata file written by each instance into `/app/runtime/instances/` on startup (as described in §6.5). This is NOT the template sentinel file; it is the per-instance registration file. |

**Post-authentication init step**: after **all startup checklist steps have
completed and MFA has completed successfully** (canonical startup sequence step 4),
the application performs a separate per-user initialisation pass.
_(The previous wording “startup checklist step 6, and before steps 7 and 8” was a
drafting artefact and has been superseded by this corrected wording.)_
- If `user_<username>.config.json` does not exist, it is **created with defaults**
  and logged at INFO level.
- If the file exists but the `"active_config"` key references a missing or renamed
  file, a **user-visible in-app recovery dialog** is shown offering two options:
  **"Reset to defaults"** (create a fresh `user_<username>.config.json` with default
  values) or **"Choose another config"** (open a file picker scoped to
  `/app/config/` to select a replacement). No manual JSON editing is required.
  This condition is not part of the global heal sequence.
This post-auth pass is separate from and runs after the global startup heal.

After the heal sequence, if **any recovery actions were taken**, the application
displays a summary prompt **after the §9 greeting screen and before the main window
opens**:

> *"We restored one or more configuration items to defaults due to errors.  
> Would you like to view the details?"*

The prompt is a **modal dialog** with a single **“OK”** button. The user must
dismiss it before the main window opens; no other action is offered (the dialog is
notification-only, not decision-making). The application always proceeds to the main
window after the user dismisses the prompt — this is mandatory and not optional.
All heal actions are written to the per-day log file at WARNING level.
- **Pre-authentication heal events** use `system` as the username token:
  `logs/system/YYYY-MM-DD-system.log` (§6.5). **The apparent doubling of `system`
  in the path is intentional**: `logs/system/` is the log category directory;
  `system` in the filename is the username token for pre-authentication events.
  This mirrors the pattern used by per-user logs (e.g., `logs/system/YYYY-MM-DD-admin.log`)
  and is not a naming error.
- **Post-authentication heal events** (post-auth init step) are buffered in-memory
  in `self._post_auth_heal_events: list[HealEvent]` during the pre-authentication
  phase (when the username is unknown), then flushed to the per-user log after
  successful login: `logs/system/YYYY-MM-DD-<username>.log`.
  **`HealEvent`** is defined in **`src/core/heal.py`** and is a **Ph1 deliverable**.
  This class must exist before the Ph1 gate; it is the typed event object used to
  buffer and deserialise all heal actions taken during startup.

### 8.5 Automatic Backup on File Open
Every time the application opens a workbook file for editing, a **versioned backup is
created automatically** before any user interaction with the file is permitted:
- The backup is written via `backup_service.py` through `centralized_file_operations.py`.
- Backup filename format: `<original_name>_backup_<YYYYMMDD_HHMMSS>.xlsx` (e.g.,
  `workbook_v1_backup_20260313_143000.xlsx`).
- **Filename collision**: the scenario of closing and reopening a file within the same
  second is accepted as an extremely low-probability edge case; if it occurs, the newer
  backup silently overwrites the older one. No additional filename complexity is
  introduced to handle this scenario.
- Backups are stored in the `backups/` host directory (Docker volume `/app/backups`).
- If the backup write fails, the file open is **aborted** — the user is notified with
  a plain-language error dialog and the workbook is not opened. The failure is logged
  at `CRITICAL` level.

---

## 9. User Experience Principles

- **No unexpected data loss**: all destructive operations (close unsaved, overwrite,
  delete) require explicit confirmation. On **file close** with unsaved changes, the
  application presents a standard **3-button dialog**:
  - **Save & Close** — saves all pending changes, then closes the file (the application
    remains open).
  - **Discard & Close** — closes the file immediately without writing any changes (the
    application remains open).
  - **Cancel** — returns the user to the application; all changes remain intact.
  On **application exit** with unsaved changes, the same dialog appears with
  **Save & Exit** / **Discard & Exit** / **Cancel** labels instead.
  No silent save and no silent discard is ever performed.
- **Progressive disclosure**: advanced options are hidden behind an "Advanced" toggle;
  default views are minimal. What is "advanced" vs "default" is decided by the
  developer feature by feature; there is no formal governing rule.
- **Accessibility**: colour is never the sole indicator of state (tooltip + icon + text).
  Colour-blind safe palette is the default (WCAG 2.1 AA minimum).
- **Undo / Redo**: Ctrl+Z undoes the last **atomic edit unit** — the user's direct
  cell change plus all downstream mask-triggered propagations (including any cascades)
  are undone together as a single step. Ctrl+Y (or Ctrl+Shift+Z) re-applies the last
  undone unit. The undo stack depth is **configurable per user** (default: **10 steps**;
  maximum: 100). **Each time a new edit is committed and the undo stack first crosses
  80% of the configured depth**, the application warns the user about potential memory
  and performance impact. (Example: with default depth 10, warning fires at ≥8 entries;
  with depth 50, at ≥40.) This warning is shown **once per session** — the first time
  the threshold is crossed. Subsequent commits while at or above 80% show a
  **lightweight non-modal indicator** (such as a yellow triangle in the status bar
  or a brief auto-dismissing toast — e.g., "Undo stack near capacity"); the full
  warning dialog is not repeated. If a value above 100 is found in the
  config file (e.g., via direct edit), the application **warns the user** and
  **silently caps it at 100** on load. **When the user next saves Preferences, the
  corrected (capped) value of 100 is written to disk; the out-of-range value is
  not preserved.**
  The **redo stack** shares the exact same depth cap as the undo stack (same maximum,
  same per-user setting). Currently, both stacks are governed by the same single
  `undo_depth` setting; separate depth caps per stack are a known future enhancement
  item. This shared limit is configured via
  **Preferences → Edit → Undo & Redo** and documented in the user-facing help.
  Undo history is maintained for the **current file session** (from file open to
  file close); closing a file clears both the undo and redo stacks for that file.
  **"Session" in the undo 80% warning context means the file session** — it resets
  when the file is closed (not when the application restarts with the same file open).
  **Toolbar buttons**: dedicated **Undo** and **Redo** toolbar buttons must always be
  visible when a file is open. Activating them is equivalent to Ctrl+Z / Ctrl+Y
  respectively. When no file is open, the Undo and Redo toolbar buttons are
  **hidden entirely** (not grayed out).
- **Startup checks** (performed in this order, displayed with ✅/⚠️/❌ per step):
  1. Template file present in `/app/templates/`.
  2. Template SHA-256 integrity check (§7.3).
  3. Template companion rules module (`<template_name>_rules.py`) loadable.
  4. Circular mask dependency detection (§5.1).
  5. Stale `.lock` file cleanup — displayed as **⚠️ INTENTIONALLY SKIPPED** in the
     startup screen (feature not yet implemented; must be active before Beta).
     **Transition mechanism**: this step changes to normal active behaviour when the
     `ENABLE_STALE_LOCK_CHECK` **environment variable** is set. **`ENABLE_STALE_LOCK_CHECK`
     is an environment variable** configured in `docker-compose.yml` (not a source-code
     boolean or config-file key). The flag is activated by setting it in
     `docker-compose.yml` when the stale-lock implementation is complete and ready
     for the Beta release.
  6. User account / username required before editing is allowed (§8.3). The username
     prompt is **embedded within the startup checklist screen** — not a separate modal.
     The username is collected before any workbook is opened; no workbook exists during
     the startup sequence. The `ProjectBudgetinator` sheet auto-creation (§2.2a) occurs
     at file-open time, when the username is already known.
  7. Application configuration files readable (`user.config.json`, etc.).
  8. Cascade depth limit validation: the engine computes the maximum mask chain depth
     from the mask dependency graph and compares it against `cascade_depth_limit`
     (§5.1). This is the same configuration-aware step described in §5.1; M in
     the greeting-screen progress indicator reflects this step being step 8 of the
     startup checklist. **Empty dependency graph**: if no mask dependencies are
     defined, the check runs normally and a depth of 0 trivially passes any
     configured limit.
  After all steps complete, the startup screen displays a **summary line** showing the
  total count of warnings and recovery actions taken (e.g., *"Startup passed with
  2 warnings and 2 recoveries."*). This summary line is a **required element** of the
  startup screen.
  The startup screen **must** be implemented in a modern PyQt6 visual design.
  The Tkinter-era ASCII box-drawing art format is **not permitted**.
  **Note:** a partial Tkinter-based startup implementation exists and **must be
  replaced** with the PyQt6 implementation before the Ph1 gate.
  **This replacement is tracked as an explicit item in `docs/OPEN_ITEMS.md`.**
  Beyond this constraint, the visual layout is the developer's discretion.

  After the startup heal sequence (§8.4) completes and all startup checks are
  displayed (reflecting the healed state), the application presents a **greeting
  screen** before the main window. The greeting screen appears **before** any heal
  recovery summary prompt (§8.4). First-time vs returning user are distinguished by
  the `"onboarding_complete"` key in `user.config.json`:
  - **First-time user** (`"onboarding_complete": false`, **or the key is absent**):
    a Welcome screen informs the user that the application will create the required
    directories. A missing key is treated identically to `false`. The user must
    confirm ("OK") or exit.
  - **Returning user** (`"onboarding_complete": true`): a Welcome Back screen is shown.
    The user may disable it via
    **Preferences → Startup → Show Welcome Back Screen** (stored as
    `"show_welcome_back": true/false` in `user.config.json`).
  Both variants display a step progress indicator ("Step N of M — …") during loading.
  M is the **greeting screen's own step count** (e.g., 3–4 steps depending on whether
  it is the Welcome or Welcome Back variant). M is **not** the count of startup
  checklist steps and is **not** hardcoded to 8; the value is determined by the
  greeting-screen flow at implementation time. **The exact step sequences for both
  Welcome and Welcome Back must be specified and documented before the Ph1 gate;
  they are Ph1 deliverables.** The greeting screen appears after
  the startup checklist has completed.

- **Localisation-ready**: all user-visible strings are in a single strings module;
  no hardcoded UI text in logic modules.
- **Recent-change highlighting**: the last N cell edits in the current file session
  are highlighted with a gradient — the most recent change renders at full intensity;
  each successive prior change fades proportionally. The default visible depth is
  **3 changes**. **"Depth" means the last N *distinct cells* most recently modified —
  not edit events; editing the same cell 5 times counts as 1 toward the depth count.**
  Both the depth and whether highlighting is active are
  **user-configurable** (stored in `user.config.json` under `"change_highlight"`:
  `"enabled": true/false`, `"depth": 3`). When a file is open, the active highlight
  state is also written to the user-action journal (§8.3) so that another user
  reviewing the audit trail can identify recently modified cells.
  **Highlight state changes are recorded as a distinct journal entry type** with
  `event: "highlight_change"` and a `highlight_state` field; the §8.3 schema is
  extended to include event-typed entries alongside the standard cell-edit entries.
  **Schema for `highlight_change` entries**: `{ timestamp, user, sheet, event_type,
  highlight_state: { enabled, depth } }`. The fields `cell_address`, `old_value`,
  `new_value`, and `mask_triggered` are **omitted** from `highlight_change` entries
  (they are not applicable).
  **Undoing an edit (Ctrl+Z) removes the corresponding cell entirely from the
  recent-change highlight display**: the highlight depth count decreases and the
  remaining highlights shift up accordingly. This removal is unconditional — if the
  same cell was edited multiple times during the session and then one edit is undone,
  the cell **disappears entirely** from the highlight regardless of earlier edits
  to that cell. There is no partial-highlight state where a cell remains highlighted
  based on a prior edit after a subsequent edit to the same cell has been undone.

- **Application theme**: during the alpha and beta phases—and continuing into rc
  and stable releases—the application provides **light** and **dark** built-in
  themes, switchable via Preferences and stored as `"theme": "light" | "dark"` in
  `user.config.json`. The light/dark theme feature is **not removed or restricted
  at rc or stable**; it persists through all release phases. Full user-selectable
  colour schemes and font customisation are deferred to post-beta as a named future
  preference item (tracked in `docs/OPEN_ITEMS.md`).

- **Preferences panel hierarchy** (layout otherwise left to implementation):
  - `Preferences → General` — theme, language, default file paths, mismatch export mode
  - `Preferences → Startup` — startup verbose mode, Welcome Back screen toggle
  - `Preferences → Edit → Undo & Redo` — undo/redo stack depth (`undo_depth`)
  - `Preferences → Edit → Change Highlighting` — highlight enabled/disabled, depth (`change_highlight.*`)
  - `Preferences → Edit → Mask Engine` — cascade depth limit (`cascade_depth_limit`)
  - `Preferences → System` — lock timeout, journal session counter
    (**`journal_session_count`** is displayed as **read-only** in this panel — visible
    but not user-editable; the counter is managed exclusively by the application)
    - `Preferences → System → Cleanup` — selective deletion of archived log and journal
      files. **Cleanup scope is limited to archived files only**: `logs/system/archive/`
      and `logs/user_actions/archive/`. The directories `logs/comparisons/`,
      `logs/comparisons/snapshots/`, and `logs/rejected_files_reports/` are **not
      subject to cleanup from this panel**; those directories accumulate independently
      and are managed outside the app.
  - `Preferences → Administration → User Management` — admin-only; grayed out
    and non-interactive for regular (non-admin) users

- **Startup diagnostic verbosity**: the startup diagnostic display supports two modes:
  **verbose** (default) — every checklist step and its outcome is shown;
  **silent** — only failures and warnings appear, with a green summary indicator when
  all checks pass. **Note**: Step 5 (**⚠️ INTENTIONALLY SKIPPED**) is a warning state
  and therefore **always appears even in silent mode** regardless of other results.
  Stored as `"startup_verbose": true | false` in `user.config.json`,
  configurable via Preferences.

### 9.1 Application Menu Structure

The top-level menu bar contains four fixed menus: **File | Preferences | Tools | Help**.

**File** drop-down items (order is canonical; `───` denotes a visual separator):

    1. Open
    ───
    2. Save
    3. Save As
    ───
    4. Backup
    ───
    5. Clone
    ───
    6. Compare
    ───
    7. Create from Template
    8. Create from Scratch
    ───
    9. Modify
        ├── Add Partner
        ├── Edit Partner
        ├── Delete Partner
        ├───
        ├── Add Work Package
        ├── Edit Work Package
        └── Delete Work Package
    ───
    10. Restore
    ───
    11. Exit

**Preferences** — opens the Preferences panel (§9.2).

**Tools** drop-down items:

    1. Dev Tools
    ───
    2. Diagnostics

**Dev Tools** is implemented in `src/devtools.py` (see P-10) and provides three
components:
- **Debug Console** — live in-app log viewer and diagnostic console.
- **Developer Mode Toggle** — enables verbose developer-facing output and exposes
  internal state panels not visible to regular users.
- **Placeholder Integration** — entry point for future developer tooling; all stubs
  are registered via `not_implemented_yet()` in `devtools.py`.

In the production Docker image (where `devtools.py` is excluded via `.dockerignore`),
the **Dev Tools menu item and its sub-menu are absent from the Tools menu entirely**
— not grayed out, but not rendered at all. The Tools menu in production contains only
**Diagnostics**. Implementation: a conditional import at menu-construction time in
`gui/main_window.py`:
```python
try:
    import src.devtools as _devtools
    _DEVTOOLS_AVAILABLE = True
except ImportError:
    _DEVTOOLS_AVAILABLE = False
```
The **Dev Tools** item and its sub-menu are added only if `_DEVTOOLS_AVAILABLE is True`.
This is the **sole approved mechanism** for environment-conditional menu rendering in
this application.

**Diagnostics** opens the startup diagnostics dashboard. The dashboard displays each
startup check category (corresponding to the startup checklist steps in §9) as a
selectable row. Clicking a row expands its detailed output. The dashboard is
read-only; no configuration changes can be made from within it.

**Help** — placeholder; opens a text window with three text elements:
- Title: **"Hub"**
- Bold subheading: **"Attention needed"**
- Standard body text: *"Help menu"*

**Note:** the above Help text elements are **temporary placeholder labels**, permitted
only during **Ph0**. They **must be replaced before the Alpha release**; Help content
placeholders are not permitted in Alpha or any later release. Definitive Help content
is a deferred item tracked in `docs/OPEN_ITEMS.md`. When properly implemented, the
Help window must be an **independent non-modal top-level pop-up window** — it must
not be embedded in the main window, block the main window, or behave as a modal
dialog.

**File menu item enabled/disabled rules** (items are grayed out and non-interactive
when the condition is not met; user-permission graying applies on top of these):

| Menu item | Requires open workbook | Notes |
|---|---|---|
| Open | No | Always enabled |
| Save | Yes | Disabled when no workbook is open; also disabled when no unsaved changes exist. **"Unsaved changes"** are defined as user-committed cell edits or structural actions (e.g., add/delete WP, add/delete partner). Mask-engine recalculations that fire automatically as a result of a user edit do **not** independently mark the workbook dirty; only the user-committed action that triggered them does. |
| Save As | Yes | Disabled when no workbook is open |
| Backup | Yes | Disabled when no workbook is open |
| Clone | Yes | Disabled when no workbook is open |
| Compare | No | Always enabled; minimum 2 files required within the flow |
| Create from Scratch | No | Always enabled |
| Create from Template | No | Always enabled |
| Modify → Add Partner | Yes | Disabled when no workbook is open |
| Modify → Edit Partner | Yes | Disabled when no workbook is open |
| Modify → Delete Partner | Yes | Disabled when no workbook is open |
| Modify → Add Work Package | Yes | Disabled when no workbook is open |
| Modify → Edit Work Package | Yes | Disabled when no workbook is open |
| Modify → Delete Work Package | Yes | Disabled when no workbook is open |
| Restore | Yes | Disabled when no workbook is open; also grayed if no backups exist for the open workbook |
| Exit | No | Always enabled; presents unsaved-changes dialog when applicable |

Any addition, removal, or reordering of top-level menu items or drop-down sub-items
— **including `Modify` sub-items** — requires a constitution update before the
change is implemented in code.

### 9.2 User Preferences

All preferences persist in `user.config.json` unless noted otherwise.
The **governed configuration directory** for all user config files is `/app/config/`
(flat layout). Per-user files follow the naming convention `user_<username>.config.json`
and `diagnostic_<username>.config.json`; there are no per-user subdirectories.

| Preference | Config key | Default | Notes |
|---|---|---|---|
| Theme | `"theme"` | `"light"` | `"light"` or `"dark"`; full colour/font customisation deferred to post-beta |
| Startup diagnostic verbosity | `"startup_verbose"` | `true` | `true` = verbose; `false` = silent |
| Show Welcome Back screen | `"show_welcome_back"` | `true` | First-time Welcome is never suppressible |
| Active user config file | `"active_config"` | current filename | Stores the **filename only** (not an absolute path); resolved within `/app/config/` (flat layout). **The `active_config` key is always self-referential: it stores the filename of the file that contains it. After any rename or load operation, the key inside the renamed/loaded file is updated to match the new active filename; it never points to a different file.** When a new config file is loaded, the current file is renamed `active_config_till_YYYY-MM-DD` (with `_1`, `_2`, … suffix if multiple switches occur the same day); the newly loaded file becomes `active_config`. If the referenced file is moved or renamed outside the application, an **in-app recovery dialog** is shown offering: **"Reset to defaults"** (create a fresh default config) or **"Choose another config"** (file picker scoped to `/app/config/`). This condition is not part of the global heal sequence. |
| Default file open location | `"default_open_path"` | `""` (blank) | Blank until set. The file picker seeds use a priority order: **last-used path** (if available) → **`default_open_path`** (if set) → `/app/workbooks/` (new install default). |
| Default file save location | `"default_save_path"` | `""` (blank) | Blank until set. **`default_save_path` is a fallback seed only**: the primary seed for the save dialog is the **last-used save path** (from the session or from a previous session, persisted separately). `default_save_path` is used only when no last-used path is available (e.g., new install). New install default: `/app/workbooks/`. |
| Recent-change highlight depth | `"change_highlight.depth"` | `3` | See §9 — Recent-change highlighting |
| Recent-change highlight enabled | `"change_highlight.enabled"` | `true` | Toggle on/off |
| Undo stack depth | `"undo_depth"` | `10` | Maximum enforced: 100; see §9 — Undo/Redo |
| Cascade depth limit | `"cascade_depth_limit"` | `5` | Maximum mask cascade chain depth (§5.1); user-adjustable 1–100; warns user if value > 100 (caps at 100) or > 49 (performance/stability advisory); matches undo stack cap behaviour |
| Lock timeout | `"lock_timeout"` | `30` | Minutes before a stale `.lock` file is auto-cleared at startup (§6.6). Not yet active — see OPEN_ITEMS. |
| Journal session counter | `"journal_session_count"` | `0` | Incremented immediately **after MFA completes successfully** (not at checklist step 6 login; not at application launch — pre-MFA exits do not increment); triggers archive at 50 sessions (§8.3). Reset to 0 if `user.config.json` is deleted. |
| UI language | `"language"` | `"en"` | **Future item** — language-selector UI deferred; key reserved in config now. Accepts **ISO 639-1 two-letter codes** (e.g., `"en"`, `"de"`, `"fr"`); unknown codes are silently replaced with `"en"` on load and a WARNING is logged. |
| Mismatch report export mode | `"mismatch_export_mode"` | `"always_ask"` | `"always_ask"` = file-save dialog shown per export (default); `"auto_save"` = automatically saved to `/app/logs/rejected_files_reports/` with no prompt. Configurable via `Preferences → General`. |
| Onboarding complete | `"onboarding_complete"` | `false` | `false` (or absent key) = first-time user flow; set to `true` on onboarding completion. Absent key treated identically to `false`. May be reset to `false` via application settings to re-trigger onboarding. |

**UI-action preferences** (not stored as config values; each requires an explicit
confirmation step before executing):
- **Create new user config** — creates a fresh default profile.
- **Merge config files** — interactive diff/merge prompt: *"Found similar settings in
  backup. Merge them into your current configuration?"*
- **Delete user preferences** — warning prompt: *"All preferences will be removed.
  A new default configuration will be created."*
- **Load Config from File** — opens a file picker to select a `user_<username>.config.json`
  file to load. The currently active config file is renamed following the `active_config`
  rename convention (§9.2 table) and the selected file becomes the new active config.
  Updates the `"active_config"` key accordingly. **Loading another user's config is a
  full adoption**: the admin's current active config is replaced for the remainder of
  the session; this is not a read-only inspection of another user's config. **Loading
  another user's config file is an admin-only action** — if the selected file belongs
  to a different user (its filename prefix does not match the currently logged-in
  username), the operation requires both the currently logged-in user to be an admin
  **and** the admin must **re-enter their own password** to confirm before loading
  proceeds (the other user's credentials are not required).
  **Config files whose filename does not match the `user_<username>.config.json`
  naming convention** are treated as belonging to another user and trigger the same
  admin-lock requirement (admin role + password re-entry).

### 9.3 File Operation Dialog Flows

The following canonical dialog flows govern File menu operations and Modify
sub-operations that involve multi-step user interaction. Any change to these flows
requires a constitution update before the change is implemented in code.

#### Open
1. A **file picker dialog** opens **pre-seeded using the §9.2 priority order**:
   last-used path (if available) → `default_open_path` (if set) → `/app/workbooks/`
   (new-install default) — the user navigates to and selects the `.xlsx` workbook file
   to open. **The file picker is restricted to `/app/workbooks/`; navigation outside
   this directory is not permitted.** (§2.2a governs this constraint; the general
   navigation exemption does not apply to the matching-file open picker.)
2. The selected file is processed via the **authoritative file-open sequence**:
   1. **Load into memory** — the `.xlsx` file is read into the application's in-memory
      workbook model.
   2. **Checksum evaluation** (§11) — the `workbook_checksum` at
      `ProjectBudgetinator!B2` is compared against a freshly computed checksum.
      - If the checksum **matches** (or is absent — treated as auto-baseline): proceed.
      - If the checksum **mismatches**: present the **re-baseline prompt** (step ii.a).
   2a. **Re-baseline prompt** — user is asked whether to accept the new checksum.
       If accepted: checksum is updated and the sequence continues.
       If declined: `rebaseline_declined: true` is recorded; sequence continues
       (the user may still open the file).
   3. **Structural validation** (§2.2b) — validate the workbook structure against the
      active template. If validation fails, the mismatch report is shown (§2.2b) and
      the file-open sequence is **aborted** (no backup created, file not opened).
   4. **Auto-create `ProjectBudgetinator` sheet** (§2.2a) — if the sheet is absent,
      it is created with default fields at this point.
   5. **Automatic backup** (§8.5) — a versioned backup is written to `/app/backups/`.
      If the backup write fails, the file-open is aborted.
   6. **Open for editing** — sheets are rendered in the UI, the undo stack is
      initialised, and the file lock (§6.6) is acquired.
3. If validation fails at step ii.3, the mismatch report is shown (§2.2b) and no
   backup is created.

This flow is also triggered by drag-and-drop of a `.xlsx` file onto the application
window (same validation and backup logic applies).

#### Backup
1. A dialog displays the **current workbook state** to be saved. The filename defaults
   to `<original_name>_backup_<YYYYMMDD_HHMMSS>.xlsx`.
2. The user may edit the backup filename or accept the default.
3. **Confirm / Cancel** buttons. On confirm, the backup is written to `/app/backups/`
   via `backup_service.py` through `centralized_file_operations.py`. Cancel returns to
   the main window with no action taken.

#### Clone
1. A **file picker dialog** opens — the user selects the source file to clone.
2. A **second dialog** opens where the user can edit:
   - Destination directory (browseable, **restricted to `/app/workbooks/`** —
     the file picker does not allow selecting a directory outside this path, matching
     the "Save as copy" restriction in §6.6)
   - Filename (editable text field)
   - File extension (`.xlsx` only; the field is pre-filled and **not user-editable**
     to prevent creation of non-xlsx files that cannot be validated against the template)
   - Project name (free-text field)
3. **Confirm / Cancel** buttons. Cancel returns to the main window without changes.

#### Compare
**If no template is installed in `/app/templates/` when Compare is invoked, the
operation is blocked with a clear error before the file picker opens.**
The file picker is **not dynamically filtered**; all `.xlsx` files are selectable.
Validation runs after the user clicks Confirm (not inside the picker).
1. The user selects **between 2 and 3 files** to compare (minimum 2, maximum 3)
   using one of two picker modes:
   **(A) multi-select** — a single dialog where 2–3 files are selected simultaneously;
   **(B) sequential** — a dialog with an "Add another file" button allowing files to
   be added one at a time (Confirm is enabled only once at least 2 files are selected).
   The user chooses the preferred mode **per invocation**; this preference is
   **not stored**.
   After selection, each file is **validated against the active template** (same
   structural check as §2.2a). A file that fails validation cannot participate in
   the comparison; the user is shown the mismatch report for that file and must
   remove it from the selection before proceeding. Only structurally matching files
   may be compared.
2. The **first file selected is designated the reference file** by default.
   If the OS file picker returns selected files in an unpredictable order (i.e., the
   selection order cannot be determined by the application), the application assigns
   the reference file **lexicographically** (by filename, ascending) — this is the
   platform-agnostic, deterministic tie-breaker. **Compare mode A (multi-select)
   always uses lexicographic ordering** as the reference assignment rule, regardless
   of the order in which the user clicked files in the picker (Qt click-order is not
   reliable). The application **always informs the user** that ordering could not be
   determined (this notification fires unconditionally on every mode A invocation —
   it is not platform-conditional), and allows the user to reorder the assignment
   using the reference selector before comparing.
3. The user may **change the reference** at any time using a radio-button or equivalent
   selector — the difference display refreshes immediately on change.
4. Comparison results are written to `logs/comparisons/` as a timestamped JSON file
   (`comparison_<YYYYMMDD_HHMM>.json`). Per-file snapshots are written to
   `logs/comparisons/snapshots/`. Both directories are created on first use.
   At minimum, the comparison JSON must include: a list of **field values** that
   differ between files, the **partner count** per file, and the **work package
   count** per file. **This "at minimum" list is the exhaustive set of required
   fields** — all three must be present. Other fields may optionally be included
   but these three are the mandatory minimum; no field in this list may be omitted.
5. **Close** returns to the main window.

#### Create from Scratch
**"Create from Scratch"** produces a minimal empty `.xlsx` with no template structure.
It is intentionally distinct from "Create from Template".
**"Create from Scratch" files are not intended for re-opening within the application
through the normal File → Open flow** — they will fail template validation. They are
suitable for export, external tooling, or manual authoring outside the application only.
**An explicit modal warning must be shown at creation time**, before the file is written,
informing the user that: *"Files created from scratch cannot be re-opened via File →
Open. They are for export or external use only."* The user must acknowledge this warning
before proceeding.
1. The user selects a **destination path** (directory picker).
2. The user enters a **filename** and **file extension** (`.xlsx` only; the field is
   pre-filled and **not user-editable** — the extension is locked to `.xlsx` to prevent
   creation of non-xlsx files that cannot be validated against the template, consistent
   with the Clone flow).
3. **Confirm / Back / Cancel** buttons. Back returns to step 1; Cancel returns to
   the main window without creating any file.

#### Create from Template
**"Create from Template"** produces a workbook based on an installed template.
Selecting an already-created validated workbook yields the same result as selecting
a template — the structural elements (columns, headers, mask rules) of the source are
used and all data cells are cleared. This is **purely a user convenience** (both
paths produce identical output); no additional validation is applied.
1. The user selects a **destination path** (directory picker).
2. The user selects a **template or an already-created validated file** using a
   **multi-location file picker** that shows both `/app/templates/` and
   `/app/workbooks/` simultaneously. Files from the two directories are visually
   distinguished (e.g., by icon or label) so the user can clearly tell whether
   the selected file is a template or an existing workbook. **Validation runs on
   Confirm — the picker is not dynamically filtered** to only show conformant files.
3. **Confirm / Back / Cancel** buttons. Back returns to step 1; Cancel returns to
   the main window without creating any file.

#### Add Partner
1. A dialog opens with a **single combined entry field** for partner number and
   acronym (format `P<number> <acronym>`, e.g., `P2 ACME`).
2. If the entered partner number already belongs to an existing partner, a **collision
   dialog** appears: *"Partner already exists — would you like to Edit/Review this
   partner, or add a different new partner?"*
   **Collision is detected on the numeric partner number alone** (the `<number>` in
   `P<number> <acronym>`), not on the full `P<number> <acronym>` string. For example,
   entering `P2 NewAcronym` when `P2 OldAcronym` already exists triggers a collision
   because the numeric part (`2`) matches.
   - **Edit/Review**: the partner's worksheet is opened in edit mode. Flow ends here.
   - **Add a different new partner**: a new dialog lists all current partners with a
     field for the new partner entry. Return to step 1.
3. If no collision, all partner fields (as defined in `docs/specs/partner_wp_schema.json`)
   are presented for entry.
4. **Commit / Cancel** buttons. On commit, a new worksheet named `P<number> <acronym>`
   is created and all partner fields are written.

#### Edit Partner
1. A dialog prompts the user to enter the partner number and acronym
   (format `P<number> <acronym>`).
2. If the entered value matches an existing partner worksheet, all partner fields are
   displayed for editing. The **currently saved value is shown directly to the left of
   each input field**, allowing the user to compare the existing value against the new
   entry before committing. **The partner’s numeric identifier (the `<number>` in
   `P<number> <acronym>`) is immutable once the partner is created — it cannot be
   changed via Edit Partner. Only the acronym, financial fields, and other non-identity
   fields may be edited. Changing the numeric identifier requires deleting and
   re-creating the partner.**
   If the entered value does **not** match any existing partner worksheet, the input
   field changes to a **light rose** background and the text *"No matching Partner
   found."* is displayed inline. The user may enter a new value or click **Cancel**.
3. **Commit / Cancel** buttons. On commit, all formulas and fields across the workbook
   are updated accordingly.

#### Delete Partner
1. A dialog prompts the user to enter the partner number and acronym
   (format `P<number> <acronym>`).
2. If the entered value matches an existing partner worksheet, a **confirmation prompt**
   is shown listing the partner to be deleted.
   **Note**: P1 (Coordinator) cannot be deleted; the application blocks the operation
   if P1 is entered.
   If the entered value does **not** match any existing partner worksheet, the input
   field changes to a **light rose** background and the text *"No matching Partner
   found."* is displayed inline. The user may enter a new value or click **Cancel**.
3. **Commit / Cancel** buttons. On commit, the partner worksheet is deleted and all
   related formulas and fields across the workbook are updated accordingly.

#### Add Work Package
1. A dialog opens showing the **current work package count**. The dialog title is
   always **"Add Work Package"** regardless of whether the count is being increased
   or decreased; only an**in-dialog heading** changes to indicate WPs are being
   removed (e.g., *"Reducing Work Package Count (WPs will be removed)"*).
2. The user enters the new target count in a **"Change to"** field.
   **Hard-block validation at step 2**: a count of 0 or below is a hard block;
   it is rejected with an inline validation error **at step 2**, before any comparison
   to the current WP count. This check fires first; the comparison to current count
   is only evaluated after the ≥1 guard passes.
   - If the value entered is **lower** than the current WP count, the flow transitions
     to the **Delete Work Package** confirmable warning path: a confirmable warning
     dialog appears showing all affected partners and their non-zero values for the
     WPs to be removed. The dialog label changes to indicate WPs are being removed
     by count reduction (not individually deleted). The user may choose **Proceed**
     (continue to step 3) or **Cancel** (return to step 1 with no changes made).
3. The dialog displays a table of all partners with the new WP column pre-filled
   with `0` for every partner. The user may overwrite any value before committing.
   **There is no Back button at step 3** — this confirmation step presents only the
   partner-value table and the Commit/Cancel buttons; Cancel is the only exit.
   This is intentional.
4. **Commit / Cancel** buttons. On commit, the new WP column is added to all partner
   sheets with the entered values (defaulting to `0` where not overwritten).

#### Delete Work Package
1. A dialog opens prompting the user to enter the **WP number(s) to delete**
   (e.g., `WP1`, `WP3`). **Input format**: comma-separated list only
   (e.g., `WP1, WP3`). Ranges (e.g., `WP1-WP3`) and space-separated entries
   (e.g., `WP1 WP3`) are not supported and are rejected with a validation error.
2. If any partner has a **non-null, non-zero value** in a targeted WP, a
   **confirmable warning dialog** appears showing all affected partners and their
   non-zero values. The dialog presents **Proceed** (advances to step 3) and
   **Cancel** (returns to the main window with no changes applied).
3. **Commit / Cancel** buttons. Cancel returns the user to the main window with no
   changes applied.
   A **Back** button is also presented at step 2, returning the user to step 1.
   **There is no Back button at step 3** of the Delete Work Package dialog — step 3
   is a confirmation-only step; Cancel is the only exit. This is intentional.

#### Edit Work Package
1. The user **selects one or more partners** from a partner list.
2. The user **selects one or more WPs** to edit.
   ("Already-established" means WPs that exist in the workbook — all WPs are
   selectable regardless of whether their values are zero or non-zero.)
3. Values are entered for the selected partner/WP combinations.
4. **Commit / Cancel** buttons. Commit writes all changes to the affected partner
   sheets simultaneously.

#### Restore
**The Restore menu item (§9.1) is disabled and grayed out if no backup files exist
for the currently open workbook.** The dialog below is only reachable when at least
one backup file exists.

1. A dialog lists **available backup files** for the currently open workbook (sourced
   from `/app/backups/`), sorted newest-first.
2. The user selects a backup to restore from.
3. A **confirmation prompt** is shown:
   *"Restoring this backup will overwrite the current workbook. All unsaved changes
   will be lost. Proceed?"*
4. **Confirm / Cancel** buttons. On confirm, the application first creates an
   automatic backup of the **current workbook state** (via `backup_service.py`
   through `centralized_file_operations.py`) before overwriting; **if this pre-restore
   backup write fails, the Restore operation is aborted** (mirrors the §8.5 rule: a
   backup failure always aborts the associated operation). **If a pre-restore backup
   with the same generated filename already exists, the newer backup silently overwrites
   it; this is acceptable and intentional (same collision behaviour as §8.5).**
   Then the selected backup file replaces the current workbook file and the workbook
   is reloaded.
   On cancel, the user is returned to the main window with no changes made.

---

## 10. Security

- Follows OWASP Top 10 mitigations relevant to desktop file-processing applications.
- All file paths are validated before use (`src/utils/centralized_file_operations.py`,
  the canonical module for all file I/O).
- No shell execution with user-controlled input.
- No credentials stored in plaintext; user profiles use hashed identifiers.
  **Argon2id is the sole approved hashing algorithm.** Authentication requires the
  user to supply a username plus **exactly one** additional identity factor (e.g., a
  registered email address or an app-generated token). A bare username without a
  second factor is not sufficient. **Account creation must provision exactly one
  second factor; an account with both `mfa_secret` and `registered_email` null is
  invalid and must not be created.**
  **Exception — seeded accounts**: accounts seeded by `scripts/init.py` intentionally
  start with both `mfa_secret` and `registered_email` null (the pre-initialization
  state). These accounts are **locked and unusable** until first-run initialization
  completes (i.e., MFA secret set and registered email set via `scripts/init.py`).
  Any login attempt against an account where both fields remain null results in a
  **hard fail** — authentication is blocked at the credential-check step and no MFA
  prompt is shown. The account becomes active only after first-run initialization is
  complete.
  **MFA or token-based multi-factor authentication
  is implemented in the development phase — it is not deferred** (confirmed decision
  2026-03-14). Hashed credentials are stored in a **host-side config file** within
  the Docker volume (`/app/config/`), seeded by `scripts/init.py` (§7.3). The specific
  MFA implementation approach (registered email, app-generated token, or equivalent)
  is determined at implementation time and documented in the **MFA feature branch**;
  complete MFA implementation is deferred to that branch (which must be merged before
  the Beta release). **If a registered email address is used as the second factor**:
  it is entered via `scripts/init.py` at setup time and stored in `accounts.json`
  (§7.1); no email server is required — the registered email address acts as a
  'what you know' shared-secret factor (the user proves identity by supplying the
  correct registered address, not by receiving a message).
  **Security posture acknowledgement**: this design implements a "two things you know"
  scheme (password + registered email) rather than a traditional "something you know +
  something you have" MFA scheme. This posture is **explicitly accepted** for this
  application. Security reviewers must classify it accordingly and not flag it as a
  defect requiring architectural change.
  **Changing a `registered_email`** is an **admin-only operation** achievable via
  either `scripts/init.py` (CLI) or a dedicated in-app admin flow (UI location TBD;
  tracked as an OPEN_ITEM). `scripts/init.py` is not the sole mechanism.
  MFA collection is a **separate sub-step or dialog** that runs after the startup
  checklist and before the Greeting Screen — it is not embedded as part of checklist
  step 6. **Canonical placement: step 3 of the startup sequence (§8.4).**
  **Login retry policy**: the user receives **5 total login attempts** (1 first attempt
  plus 4 retries). **The 5-attempt limit applies to the entire login attempt —
  username plus second factor combined; it is not limited to the MFA step only.**
  Any failed submission (incorrect username, incorrect second factor, or any
  combination) consumes one attempt; a countdown of **attempts remaining** is
  displayed (e.g., "4 attempts remaining", "3 attempts remaining"; this is not a
  time-based countdown). **Blank field submission is a client-side validation error**
  — an inline error message is shown (e.g., "Username is required") and the attempt
  counter is **not** decremented; only a non-blank but incorrect credential consumes
  an attempt. After 5 consecutive failures, a **warning dialog** is
  presented and a **30-minute cooldown** is enforced before any further login attempts
  are permitted. The dialog explains the cooldown reason and duration.
  **MFA cooldown state** (consecutive failure count and cooldown expiry timestamp)
  is **persisted in `accounts.json`** and enforced across application restarts.
  `mfa_cooldown_failures` tracks **consecutive failed login attempts since the last
  successful login**.
  **Cooldown reset rule**: `mfa_cooldown_failures` is reset to `0` on **successful
  login** or when `now >= mfa_cooldown_expiry` — whichever occurs first. The cooldown
  is lifted automatically on the next login attempt once the reset condition is met.
  **Reset mechanism is lazy**: there is no proactive background job that clears
  `mfa_cooldown_failures` when the expiry time passes. The reset is checked and
  applied at the start of the next login attempt. No background timer or scheduler
  is required.
- The `user` field in the audit trail stores the login username; this is
  **internal-only information** and requires no additional encryption beyond
  standard file-system permissions.
- Bandit security scan runs as part of every static analysis pass. Severity policy:
  - **HIGH**: always blocking (must be resolved before any commit).
  - **MEDIUM**: advisory during development; **blocking at phase gates**.
  - **LOW**: informational only; recorded in the report, never blocking.
- Docker containers are built with `--no-install-recommends` and scanned for CVEs
  **before any Beta release, regardless of whether it is an internal or external
  distribution** (**Approved CVE scanners**: Trivy, Grype, or Snyk CLI.
  A manual scan is acceptable for the Beta gate provided the scan report is attached
  and no HIGH-severity CVEs remain unresolved).

---

## 11. Versioning

- SemVer 2.0.0: `MAJOR.MINOR.PATCH[-pre-release]`.
- **The current version is `v0.1.0-alpha.1`** (early alpha; the formal version
  progression begins at this label. The previous `-pre-beta` label was a historical
  holdover from before the project was formalized and is now retired). The named
  release-phase progression is: `alpha` → `beta` → `rc1` → `release`.
- **Pre-release suffix rule**: at each phase transition, **only the pre-release suffix
  changes** — the `MAJOR.MINOR.PATCH` number does not change solely due to a phase
  transition. Example: `0.1.1-alpha.2` → `0.1.1-beta.1` on a phase transition (PATCH
  is preserved; only the suffix type and counter change).
- **MINOR increment**: the MINOR number increments when a meaningful feature milestone
  is completed (not necessarily aligned to a phase gate). Example: `0.1.0` → `0.2.0`.
- **PATCH increment during pre-release**: a bug fix or patch during a pre-release
  phase increments PATCH (e.g., `0.1.0-alpha.2` + bug fix → `0.1.1-alpha.2`).
- **Pre-release counter continuity**: when MINOR or PATCH increments during a
  pre-release phase, the pre-release suffix type and counter do **not** reset.
  Example: `0.1.0-alpha.2` + feature milestone → `0.2.0-alpha.2`.
- **Phase transitions reset the pre-release counter**: when the pre-release suffix
  *type* changes (e.g., `alpha` → `beta`), the counter resets to `1`.
  **Release candidates follow the same counter rules**: `rc` is a counted series
  (`rc1`, `rc2`, …). If `rc1` requires a critical fix before the stable release,
  the next iteration is `rc2`. Regression from `rc` back to `beta` is not permitted;
  only forward progression through `rc` toward stable is allowed.
  **Combined example**:
  - `0.1.0-alpha.2` + feature milestone → `0.2.0-alpha.2` (MINOR increment; suffix type and counter unchanged)
  - `0.2.0-alpha.2` + phase transition → `0.2.0-beta.1` (suffix type changes; counter resets to `1`)
  - `0.2.0-beta.1` + bug fix → `0.2.1-beta.1` (PATCH increment; suffix type and counter unchanged)
  - **Simultaneous MINOR increment + phase gate**: both rules apply independently.
    Example: feature milestone (MINOR ↑) coincides with a phase gate (alpha → beta):
    `0.1.0-alpha.2` + MINOR ↑ + gate → `0.2.0-beta.1` (MINOR incremented; counter resets
    to `1` because suffix *type* changed).
- **Breaking template schema changes** at `0.x.x` increment **MINOR** (not MAJOR);
  MAJOR stays at `0` throughout pre-release. MAJOR reaches `1` at the first stable
  production release.
- Bug fixes and non-functional changes increment `PATCH`.
- Single source: `src/version.py` → `__version__`, `__schema__`.
  `__version__` tracks the **application version** (SemVer string).
  `__schema__` tracks the **workbook structure version** (monotonic integer — not
  a SemVer string; increments whenever the workbook schema changes). They evolve
  independently; a new schema version does not force a new application version and
  vice versa. **`__schema__` increments are developer-defined**: the developer
  increments `__schema__` in `src/version.py` whenever any data-model-affecting
  change is made to the workbook structure (new sheet, new required field, changed
  field semantics, etc.). There is no automated increment.
- `pyproject.toml` version field is kept in sync via **bumpver** (run manually;
  never automatic without an explicit `bumpver update` command).
- Schema version (`__schema__`) is embedded in a dedicated hidden sheet named
  `ProjectBudgetinator` in every saved `.xlsx` file, enabling forward-compatibility
  checks. The `ProjectBudgetinator` sheet contains at
  minimum: `app_version`, `schema_version`, `created_by`, `created_with_template_id`,
  `validated_with_template_id`, `created_at`,
  `last_modified_at`, `template_checksum`, `workbook_checksum`.
  When the sheet is automatically created or partially repaired (§2.2a), fields that
  cannot be derived at creation time use these **default placeholder values**:
  `app_version` → `"UNKNOWN"`, `schema_version` → `"UNKNOWN"`,
  `created_by` → `"UNKNOWN"`, `created_at` → `"UNKNOWN"`,
  `workbook_checksum` → `"PENDING"` (note: `template_checksum` is never `"PENDING"` —
  it is always a valid hash value or absent).
  **`app_version` = `"UNKNOWN"`** records that the workbook was auto-created by the
  repair mechanism and the original authoring app version cannot be determined; it
  does not indicate a missing or broken app version at runtime.
  Auto-populating with real values is avoided because doing so would imply provenance
  the system cannot guarantee at that point.
  Both checksum fields (`template_checksum` and `workbook_checksum`) are in the
  minimum field set; see §7.3 for the template checksum and below for the workbook
  checksum. The `created_with_template_id` value is **filename-derived** (base
  filename without extension, e.g., `template_2026-03-14` for
  `template_2026-03-14.xlsx`) and is **immutable** — set at workbook creation time and
  never updated, even when newer templates are installed. The
  `validated_with_template_id` is updated each time the workbook is successfully
  re-validated against a template (e.g., when a new template is installed and the
  workbook passes the conformance check). **This update happens in-memory at
  validation time; the new value is written to disk only at the next save.
  No disk write occurs solely for this field update during file open.**
  **Close without save**: if the user closes without saving after a re-validation,
  `validated_with_template_id` reverts to its last persisted value — this is **silent
  by design** (no warning is shown). Validation will simply repeat on the next open.
- The `ProjectBudgetinator` sheet is **program-managed only**. The application blocks any
  attempt to edit it directly. **Direct edits are blocked by application-level
  validation, not by workbook-level protection** — openpyxl does not enforce write
  protection; the application simply refuses to write user-initiated changes to the
  sheet. During **development phases** (alpha through beta),
  the sheet uses standard Excel hidden (`xlSheetHidden`) — unhideable via the
  right-click sheet-tab menu, enabling developer inspection. From the **rc (release
  candidate) phase onwards** (rc and stable/production), it is set to
  `xlSheetVeryHidden`, which requires code to unhide. **The transition from
  `xlSheetHidden` to `xlSheetVeryHidden` is automatic**: the application checks the
  current app version on save and upgrades the sheet visibility setting without
  any manual step. This distinction must be
  documented in `docs/template_packaging_guide.md` (a Ph1 deliverable — see §7.3 OPEN_ITEM).
- **Workbook SHA-256 checksum**: each saved `.xlsx` workbook carries its own SHA-256
  checksum, separate from the template checksum (§7.3). **`template_checksum` stores
  the checksum of the template at the time the workbook was last successfully
  validated** — not the current template checksum at read time. If the template has
  been updated since the last validation, `template_checksum` reflects the older
  validated-against version until the workbook is re-validated and saved.
  The workbook checksum is
  computed **on file close** over the **complete file content excluding the
  `ProjectBudgetinator` sheet** (same exclusion rule as §7.3, to avoid circular
  dependency). This on-close write is **idempotent** — the checksum is always written
  on file close regardless of whether the file content changed. The checksum is stored in cell **`ProjectBudgetinator!B2`** (authoritative locked address;
  determined during Ph1 implementation; must not be changed without a constitutional
  amendment). **Once the cell address is determined,
  it must be documented in this constitution or in `docs/template_packaging_guide.md`
  before the Ph1 gate. The checksum cell address is a
  pre-Ph1 prerequisite for the Dockerfile: the Docker image build step requires
  it to inject the default template’s checksum at build time, so this address
  must be finalized before the Dockerfile is written.** On each subsequent file open, the
  checksum is recomputed using the same exclusion rule and compared against the stored
  value. **Check order on file open: the checksum check runs first — structural
  validation (§2.2b) runs only if the checksum resolves (i.e., passes, is re-baselined,
  or is accepted despite a decline). An absent checksum (the `ProjectBudgetinator`
  sheet is missing, or the sheet is present but the `workbook_checksum` field is
  absent) is not an error — it automatically passes the check and triggers
  auto-baseline creation (§2.2a).** A mismatch triggers the re-baseline prompt
  described below.
- **If a user opens a saved `.xlsx` in Excel and saves it directly**, file bytes change
and may invalidate the `ProjectBudgetinator` SHA-256 checksum. On next open, the application
**prompts the user** to confirm the re-baseline before proceeding. Upon confirmation,
the checksum is updated. This is treated as a normal workflow, not a security event.
  **If the user declines re-baseline**: a warning is displayed for the session. The
  non-rebaselined status is recorded in the `ProjectBudgetinator` sheet as a dedicated
  field (`rebaseline_declined: true`). The user may still open and edit the file.
  On every subsequent open where `rebaseline_declined: true` is set, the application
  displays: *“This file was not rebaselined before its last edit. Would you like to
  rebaseline now?”* The prompt repeats on each open until the user accepts.
  When the user **saves the file** after declining re-baseline, a fresh checksum is
  computed over the complete saved file (excluding the `ProjectBudgetinator` sheet
  per §7.3) and written to the `ProjectBudgetinator` sheet. The `rebaseline_declined`
  flag is cleared on save.
  **Close-without-save after declining re-baseline does NOT write a new checksum.**
  If the user closes the file without saving after declining re-baseline, the
  `rebaseline_declined: true` state is preserved in the file for the next open —
  no checksum update occurs on close-without-save.
  **`rebaseline_declined` is not a minimum `ProjectBudgetinator` field.** It is
  added to the sheet only when the user first declines re-baseline; it is not
  initialised at sheet creation time. **An absent `rebaseline_declined` field is
  treated as equivalent to `false`** (i.e., the user has not declined re-baseline).

**Phase-to-version label mapping** (see §12 for full phase definitions and gate
criteria):

| Phase | Version label at gate | Scope summary |
|-------|-----------------------|---------------|
| **Ph0** ✅ COMPLETE (2026-03-24) | `v0.1.0-alpha.1` | Introduction / definition — project setup, constitution authoring, Docker baseline, source control initialisation |
| **Ph1** (current) | `v0.1.0-alpha.2` | Scaffold, Docker env, PyQt6 skeleton, template editor, file open, startup checks |
| Ph2 gate | `v0.1.0-beta.1` | Mask engine, schema-strict rejection, plausibility rules, MySQL |
| Ph3 gate | `v0.1.0-rc1` | Advanced validation, multi-user locking, audit trail viewer |
| Ph4 gate | `v0.1.0` | Standard reporting, packaging, final stable **internal** release. Ph4 `v0.1.0` is the first stable internal release. MAJOR increments to `1` only at the first stable **production** release after Ph4 validation. |
| **Production gate** | `v1.0.0` | Explicit production-readiness gate between `v0.1.0` (internal stable) and `v1.0.0` (external distribution). **Gate requirements**: security review complete, all documentation complete, no critical bugs, external distribution readiness confirmed. **If the project remains internal-only**, this gate may be bypassed and development continues at `v0.2.0-alpha.1`; `v1.0.0` is not reached. |
| Post-Ph4 | `v0.2.0-alpha.1`… | New minor revision cycle |

This mapping is a guideline; scope changes within a phase may warrant additional
version increments (e.g., `alpha.3`, `beta.2`).

---

## 12. Phase Definitions

| Phase | Scope                                                                                                                               | Gate Criteria                                                                                                                                                                              |
|-------|-------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Ph0 ✅ | Introduction / definition — project setup, constitution authoring, Docker baseline, source control initialisation. **COMPLETE** — gate passed 2026-03-24 (`v0.1.0-alpha.1` tagged on `master`; all Ph0 tasks complete, remaining open items deferred to Ph1). See §11 for phase-to-version mapping. | Project formally constituted, `master` branch established, Docker baseline confirmed runnable, this constitution ratified. **`docs/OPEN_ITEMS.md` and `docs/deviations.md` must exist** (even if initially empty) — both are Ph0 gate deliverables and foundational governance artifacts. ✅ All criteria met 2026-03-24. |
| Ph1 🔄 | **This is the current project state** (Ph1 active — started 2026-03-24). Project scaffold, Docker env, PyQt6 skeleton, template create + save (**including the complete PyQt6 table editor** for column/header definition and data type assignment), file open (matching), **mask engine stub** (functional passthrough with correct public interface — accepts rules, returns values unchanged, does not raise `NotImplementedError`; full enforcement activated in Ph2; the stub must meet 80% branch coverage at the Ph1 gate), full startup integrity checks (§9)      | All Ph1 objectives ✅, static analysis clean, Docker runs, **80% branch coverage across the entire codebase**, Google-style docstrings on **application code** (all public and private callables and classes — including `__init__`, `@property`, `@staticmethod`, and `@classmethod` methods; module-level constants excluded — in `src/` and `scripts/`; test modules and test functions are excluded from this gate requirement — test module docstrings become a gate criterion at the **Ph2 gate**), **`docs/error_codes.md` populated and all assigned `ERR-NNNN` codes registered**. **Startup checklist gate rule**: steps 1–4 and 6–8 must be implemented and passing; step 5 (`ENABLE_STALE_LOCK_CHECK`) must exist but is **INTENTIONALLY SKIPPED** — skipped via feature flag, not absent. The presence of step 5 **plus** the skip logic is the Ph1 deliverable.              |
| Ph2   | Schema-strict file rejection (non-matching) — **this means activating the Ph1 stub into full strict enforcement** (no fallback, no best-effort opens; any schema mismatch is a hard block), **mask engine** (activating the Ph1 stub), plausibility rules (**lightweight single-cell/single-row checks**; multi-cell/multi-sheet inference-based advanced validation is Ph3), **MySQL 8.4.3 introduction** (metadata and audit persistence; every file open/save/close operation is recorded as a database entry). Structured as **multiple sub-phases**; project files updated and committed after each sub-phase before the next begins. **JSON journal files continue to exist in Ph2 alongside MySQL**: file-level events → MySQL; cell-level events → JSON journals (both systems coexist; full replacement requires a future constitutional amendment). | All Ph2 objectives ✅, all mask rules exercised by tests, coverage ≥ 80% (entire codebase), mismatch report export tested, MySQL schema migrated and tested, **full stale-lock detection and healing active**, **performance benchmarks (startup time, file-open latency, maximum tested file size) defined and committed to `docs/OPEN_ITEMS.md`** (mandatory — Ph3 cannot proceed without defined benchmarks), **Google-style docstrings on test modules and test functions** (§6.4; previously exempt at Ph1). **The documented JSON→MySQL transition strategy is the first commit of Ph2** — it must be committed to `docs/` before any Ph2 sub-phase begins (this strategy document IS that first commit; it is not a Ph1 deliverable). MySQL implementation itself is a within-Ph2 deliverable. |
| Ph3   | Advanced validation rules (**multi-cell, multi-sheet, inference-based checks**), multi-user locking enhancements (enhancement of the file-based `.lock` system — §6.6; does not require MySQL), audit trail viewer — **minimum Ph3 deliverable**: a read-only in-app panel (or dialog) that displays parsed JSON journal entries and supports at least a date filter, an event-type filter, and a simple text-match search. Editing, export, and multi-file aggregation are NOT required at Ph3.                                                                   | All Ph3 objectives ✅, **80% branch coverage** (entire codebase), GDPR compliance review (**internal review against a project-maintained GDPR checklist; no external audit required**), performance benchmarks (targets defined at Ph2 gate)                                                                |
| Ph4   | Standard reporting, export enhancements, packaging, final release                                                                   | Full regression suite (**80% branch coverage, entire codebase**), **passing the performance benchmarks defined at the Ph2 gate**, **all preceding criteria met; final release tag applied *after* criteria are confirmed** (the tag is the output of passing the gate, not a prerequisite)                                                                                                                             |
| Future | Self-hosted web application, custom report authoring beyond standard export      | Deferred — not in scope for Ph1–Ph4. Re-evaluated after Ph4 stable release.                                                                                                               |

> **OPEN_ITEMS** — Performance targets (startup time, file-open latency, maximum tested
> file size) are not yet defined. **Defining these benchmarks is a mandatory Ph2 gate
> criterion; Ph3 cannot proceed without them.** Tracked in `docs/OPEN_ITEMS.md` for
> definition by the Ph2 gate.
>
> **OPEN_ITEMS** — Ph2 sub-phase breakdown (individual sub-phases, deliverables, and
> commit checkpoints) is not yet defined. The Ph2 sub-phase list must be added to
> `docs/OPEN_ITEMS.md` **after the Ph1 gate tag is applied and before the first Ph2
> commit is made**.
>
> **OPEN_ITEMS** — The Ph2 architecture decision for the JSON→MySQL audit trail
> coexistence has been resolved: file-level events go to MySQL; cell-level events
> stay in JSON journals. Both coexist in Ph2. A full strategy document must be the
> **first commit of Ph2** (before any sub-phase work begins).

> **Clarification — §6.4 documentation target vs. §12 staged exemptions**: §6.4
> is the **long-term permanent documentation target** for the project. The staged
> exemptions in this table (e.g., test-module docstrings deferred from Ph1 to Ph2)
> are **deliberate phased-delivery exceptions**, not contradictions of §6.4. Ph1 may
> legally ship without test-module docstrings; §6.4 is not violated — it is
> intentionally deferred to Ph2 by this table.

> **Clarification — GDPR checklist timing**: the project-maintained **GDPR checklist
> document** (as required by the Ph3 gate criterion above) is **not a Ph2 deliverable**.
> It must be authored and committed **by the Ph3 gate** — that is, before the Ph3 gate
> tag is applied. It is not required at Ph1 or Ph2.

---

## 13. Deviation Protocol

Any deviation from this constitution requires:
1. A written rationale in the relevant commit message (feature branch or `develop`).
   **A commit message rationale is sufficient; a formal ADR document is not required.**
   **Hotfix deviation exception**: a deviation introduced via a hotfix branch requires
   **both** a commit message rationale **and** an entry in `docs/deviations.md`. A
   commit message alone is not sufficient for hotfix deviations.
2. An update to this document if the deviation becomes the new standard.
   The decision to elevate a deviation to the new standard is made **unilaterally
   by the project author, with input from the AI pair programmer**.
3. Review at the next phase gate.

Internal contradictions within the constitution are resolved by the project author
using a **thorough AI pair-programmer review session**, covering all affected sections
before the contradiction is written into code.

Undocumented deviations found during phase-gate review are **documented** and tracked
in `docs/deviations.md` (the local deviation log). The gate may proceed; remediation
priority is determined when the deviation is reviewed and triaged.
**Exception**: deviations that affect security (authentication, MFA, encryption,
access control, or data integrity) or gate criteria **block the gate** until resolved;
they are not subject to the "gate may proceed" rule.

Contradictions discovered after code is already written are logged as undocumented
deviations in `docs/deviations.md` — unless they affect security, data integrity,
or gate criteria, in which case **immediate resolution is required** before any further
work proceeds.

Each entry in `docs/deviations.md` must include at minimum:
- **Date discovered**
- **Section reference** (e.g., §5.1)
- **Description** of the deviation
- **Rationale** (why the deviation was made or found)
- **Resolution status** (`open` / `resolved` / `elevated to new standard`)

This format may evolve; more fields may be added at later phase gates.

**Post-gate security deviation mechanics** (for security deviations discovered in
an already-merged commit on `master` after a gate tag is applied):
1. **All feature development on `develop` stops** — no merges into `develop` until
   the security deviation is resolved.
2. A **hotfix branch** is created from `master`.
3. The fix is implemented on the hotfix branch and **merged back into `master`**.
4. **`develop` is rebased** (or merged forward) from the fixed `master`.
5. Feature development resumes.

Emergency hotfix merges to `master` are permitted; only forward progress on feature
work is paused. This preserves both security and development continuity.

**Clarification authority of Q&A sessions**: answers recorded in
`CONSTITUTION_CLARIFICATION_*` documents constitute **binding amendments to this
constitution only when committed** with a §13-compliant rationale (commit message
containing the rationale, and — for hotfix deviations — a `docs/deviations.md`
entry). The Q&A document itself is analysis material that informs the amendment; it
is not the amendment. The amendment is the committed change to this document.

---

## 14. Dependencies Management

### 14.1 Adding a New Dependency
See §14.4 Developer Quick Reference below for the step-by-step workflow.

### 14.2 Versioning Policy
- All runtime dependencies are **pinned to exact versions** in `requirements.txt`.
- Development-only tools (mypy, pylint, black, isort, bandit, pytest) are pinned in a
  separate `requirements-dev.txt`. **`requirements-dev.txt` already exists in the
  repository and is not a Ph1 deliverable.**
- Desktop packaging tools (PyInstaller, Briefcase) are pinned in `requirements-build.txt`
  (separate from both `requirements.txt` and `requirements-dev.txt`). These tools are
  **not installed inside the Docker container**.
  **`requirements-build.txt` does not yet exist.** It must be created
  **immediately on first need** — when the first build-only dependency arises during
  Ph1 implementation, the file is created at that point and the dependency added. It
  must exist before the Ph1 gate.
- Upgrades follow P-11: run the full test suite before upgrading; record rationale in
  the commit message.
- Breaking upgrades are treated as deviations (§13) and require phase-gate confirmation
  of no regressions.

### 14.3 Security Scanning
- **Bandit** runs on every static analysis pass (§6.3). HIGH severity is always blocking.
- **CVE scanning** runs before any out-of-house Beta test. **Approved CVE scanners:
  Trivy, Grype, or Snyk CLI ONLY** ("PyPI Safety or equivalent" is not approved;
  use only these three tools). A manual scan is acceptable for the Beta gate provided
  the scan report is attached and no HIGH-severity CVEs remain unresolved.
- Every newly adopted dependency must pass a manual CVE check at time of adoption.
- Any CVE discovered in an existing dependency is logged as an OPEN_ITEM and triaged
  before the next phase gate.

### 14.4 Dependency Lifecycle Process

#### Developer Quick Reference (non-normative)
Quick checklist for adding a new dependency or upgrading an existing one:
1. **Rationale** — document the need in the feature-branch commit message or PR description.
2. **Licence check** — verify the library licence is compatible with the project's
   distribution scope (private/internal — see §4). GPL v3 libraries are acceptable for
   internal use. **Internal use means use within a single legal entity. Sharing the
   Docker image outside that entity constitutes distribution and triggers GPL v3 source
   disclosure obligations.** Any licence requiring source disclosure on distribution
   requires explicit approval by the project author.
   **GPL v3 annotation**: any GPL v3 dependency added to `requirements.txt` must be
   annotated with the inline comment `# GPLv3 — internal use only` on the same line.
   A **license-audit script** (**Ph2 deliverable onwards** — the Ph1 gate is exempt
   from this requirement; it is not required before Ph1) must run at each phase gate
   from Ph2 onwards to verify that all GPLv3 annotations remain present and correct.
3. **Security check** — run Bandit and verify the library's known CVE status before adoption.
4. **Pinning** — add the exact version to `requirements.txt`, `requirements-dev.txt`,
   or `requirements-build.txt` as appropriate (§14.2) via `pip freeze`. Annotate
   with a comment if a specific version deviates from latest.
5. **Test** — run the full test suite; confirm no regressions.
6. **Constitution update** — if the library is a **foundational runtime dependency**
   (database, GUI, crypto, networking, or serialization layer), update §4 and §14
   before the phase-gate merge. Minor helper libraries do not require a §4 update.
7. **Phase-gate confirmation** — breaking upgrades are deviations (§13) and require
   phase-gate confirmation of no regressions.

This reference summarises §14.4's full governance lifecycle in developer-facing terms.
For the authoritative end-to-end process, see the lifecycle steps below.

This section defines the **full governance lifecycle** for both **adding** a new
dependency and **upgrading** an existing one, including constitution updates and
phase-gate confirmation. The **Developer Quick Reference** above summarises the
steps in practical developer-facing terms; the lifecycle below is authoritative.
The lifecycle steps for any dependency addition or upgrade are:
1. **Evaluate need** — document rationale in the feature-branch commit message or PR description.
2. **Licence check** — verify licence compatibility with the project’s distribution scope (§4).
3. **Security check** — run Bandit and verify no known CVEs (§14.3).
4. **Pin version** — add the exact version to `requirements.txt`, `requirements-dev.txt`,
   or `requirements-build.txt` as appropriate (§14.2).
5. **Test** — run the full test suite; confirm no regressions; record rationale in the commit message (§14.2).
6. **Update Constitution** — if the library is a **foundational runtime dependency** (database, GUI, crypto, networking, or serialization layer), update §4 and §14. **Minor helper libraries** (date formatting, text utilities, and similar) do not require a §4 update.
7. **Phase-gate confirmation** — breaking upgrades are treated as deviations (§13) and require phase-gate confirmation of no regressions (§14.2).

This seven-step sequence is the **“lifecycle process”** referenced in P-11.

---

*End of Constitution — ProjectBudgetinator v0.1.0-alpha.1*
