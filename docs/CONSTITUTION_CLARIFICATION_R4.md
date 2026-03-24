# Constitution Clarification — R4

**Document**: `docs/CONSTITUTION_CLARIFICATION_R4.md`  
**Applies to**: `docs/CONSTITUTION.md` (Last Updated: 2026-03-21, v0.1.0-alpha.1)  
**Purpose**: Final bounded Q&A round — structural/governance ambiguities, discrepancies,
and uncertainties whose resolution would meaningfully affect implementation.  
**Scope**: Questions that could lead to contradictory implementations, security-relevant
concerns, phase-gate criteria requiring precision, or cross-cutting behaviours where
multiple sections intersect. Minor editorial items, non-blocking preferences, and
deferrable hypotheticals are excluded.  
**Status**: ANSWERED — all 34 answers recorded (Q10.2 deferred)  
**Created**: 2026-03-21  
**Last Updated**: 2026-03-21

---

## How to Use This Document

Each question is stated as a precise ambiguity derived from a thorough section-by-section
read of CONSTITUTION.md. Answers are written in the blank `**A<n>**` fields below each
question. Once all answers are recorded, the answers are applied as authoritative
amendments to CONSTITUTION.md (same workflow as R1–R3).

Numbering: `Q<section>.<index>` where `<section>` is the primary constitution section;
`<index>` is sequential within that section for this document.

---

## §1 Mission Statement

**Q1.1** The multi-instance spawn formula is specified as
`sys.executable` + `Path(__file__).resolve().parent / "src" / "main.py"`. Is this the
**authoritative, locked-in formula that code must use verbatim**, or is it an illustrative
example that may differ at implementation time (e.g., if `main.py` is relocated, or if a
`-m` module invocation is used instead)?

**A1.1** 🎯 Authoritative.
The formula:

Code
sys.executable + Path(__file__).resolve().parent / "src" / "main.py"
is the locked‑in, normative rule for Ph1–Ph4.

It is not an example. It is the canonical spawn path.

Why
Multi‑instance behavior must be deterministic and reviewer‑verifiable.

Allowing “equivalent alternatives” (e.g., python -m, relocated entrypoints) would create ambiguity in governance, packaging, and startup semantics.

If the entrypoint ever moves, the constitution must be amended — not silently diverged in code.

So: code must use this formula verbatim unless a future governance amendment changes it.

---

**Q1.2** "Full environment inherited" governs the spawned child process. Does this
explicitly include `PYTHONPATH`? If the host sets `PYTHONPATH` to something
incompatible (e.g., a conflicting package directory), is a resulting import failure in
the child process a **known accepted risk**, or must the spawn logic sanitise or
validate `PYTHONPATH` before passing the environment?

**A1.2** 🎯 Yes — PYTHONPATH is inherited exactly as-is.
And yes:
If the host sets an incompatible PYTHONPATH, import failures in the child are an accepted risk.

Why
The constitution’s rule is “full environment inherited,” not “sanitized environment inherited.”

Sanitizing PYTHONPATH would violate the principle of deterministic inheritance and could break legitimate workflows.

The application is not responsible for correcting a misconfigured host environment.

So:

PYTHONPATH is passed through unchanged.

No validation, no filtering, no normalization.

Resulting failures are considered host‑environment misconfiguration, not application defects.

---

**Q1.3** Drag-and-drop of a `.xlsx` file onto the application window is supported and
follows the same validation and backup logic as `File → Open`. Is the valid **drop
target** the entire application window frame (including any currently open modal
dialogs), or is drag-and-drop only active when the main window has focus and
**no modal dialog is open**?

**A1.3** 🎯 Drag‑and‑drop is only active when the main window is in focus and no modal dialog is open.
Why
Modal dialogs represent blocking UI states.

Accepting drops during a modal would create undefined behavior (e.g., opening a file while a confirmation dialog is active).

Qt’s event model typically routes drop events to the active widget — modals intercept these.

Therefore:

Valid drop target: the main window, when no modal is open.

Invalid: any modal dialog, or the main window while a modal is active.

This keeps the UX predictable and prevents state corruption.

---

**Q1.4** The multi-instance spawn rule is not triggered when "the current instance is
empty" (no workbook open). If the existing instance is mid-startup — startup checklist
is displaying but has not yet been dismissed by the user — is it considered "empty" for
the purpose of this rule, or is it treated as a non-empty (live) instance, and a second
instance is spawned?

**A1.4** 🎯 No — a mid‑startup instance is treated as a live, non‑empty instance.
Why
During the startup checklist, the application is already in a partially initialized state.

It is not safe to treat it as “empty,” because:

config may be loaded

environment may be partially initialized

heal operations may be in progress

Spawning a second instance during this window could create race conditions or conflicting startup‑heal operations.

Therefore
If the user attempts to open a file while the first instance is still in the startup checklist:

The existing instance is treated as non‑empty

A second instance is spawned

This is the safest and most deterministic behavior.

---

## §2 Template Authoring, File Open, and Work Package Model

### §2.1 Template Authoring

**Q2.1** The sentinel OPEN_ITEM mechanism requires "TTL must be explicitly set when the
OPEN_ITEM is resolved." Where is the TTL value stored (e.g., a field in
`docs/OPEN_ITEMS.md`, a config key, a runtime environment variable)? And who is
responsible for setting it — the developer resolving the item, or a separate
administrative step?

**A2.1** 🎯 Correct rule:
TTL is stored directly in docs/OPEN_ITEMS.md, as part of the metadata for the resolved item.

Structure example:
Code
- [RESOLVED] Clarify WP column indexing  
  - resolved_on: 2026‑03‑21  
  - ttl: 2026‑06‑21  
  - notes: …
Who sets TTL?
The developer resolving the item sets the TTL at the moment of resolution.

Why
OPEN_ITEMS is the canonical governance ledger.

TTL is governance metadata, not runtime configuration.

No environment variable or config file should influence governance timelines.

So: TTL lives in OPEN_ITEMS.md, set by the resolver.

---

**Q2.2** Archive timestamp collision: the archive filename includes a timestamp suffix.
What is the defined behaviour if two templates are archived within the **same second**,
producing an identical timestamp suffix? (E.g., does the second write fail, silently
overwrite the first, or append a counter suffix such as `_1`, `_2`?)

**A2.2** 🎯 Correct rule:
If two archives occur within the same second, the second archive receives an incrementing counter suffix:

Code
template_20260321_153045.xlsx
template_20260321_153045_1.xlsx
template_20260321_153045_2.xlsx
Why
Silent overwrite is unacceptable.

Write failure is user‑hostile.

Counter suffix is deterministic and reviewer‑friendly.

So: append _1, _2, …` as needed.

---

**Q2.3** Orphaned `_rules.py` without a paired `.xlsx`: the startup heal condition for
triggering the bundled template copy is defined as "no paired `.xlsx` + `_rules.py`."
An orphaned `_rules.py` (present without its `.xlsx`) satisfies that condition. Does
the bundled template copy trigger in this case, or is the orphaned `_rules.py`
archived (or deleted) while leaving the existing template state intact?

**A2.3** 🎯 Correct rule:
An orphaned _rules.py does NOT trigger a bundled template copy.

Instead:

The orphaned _rules.py is archived (same archive directory as templates).

The existing template state (if any) is left intact.

No bundled template is injected unless both files are missing.

Why
_rules.py alone is not a valid template.

But its presence indicates prior template activity, so we preserve it.

Injecting a bundled template would overwrite legitimate user intent.

So: archive orphan → do not copy bundled template.

---

### §2.2a Matching File Open

**Q2.4** The rule "WP columns must begin at column index 0" is stated globally with an
exemption for partner financial sheets. Does this rule apply to **every sheet in the
workbook that the application reads**, or only to sheets that contain WP-indexed
columns? Specifically: does a summary or overview sheet — which contains no WP columns
at all — need to satisfy any column-index requirement, or is the rule only evaluated on
sheets where WP columns are expected?

**A2.4** 🎯 Correct rule:
The rule applies only to sheets that contain WP‑indexed columns.

Therefore:
Sheets with WP columns → must start at index 0 (except partner financial sheets).

Sheets with no WP columns (summary, overview, metadata, etc.) → no column‑index requirement.

Why
The rule governs WP alignment, not general sheet layout.

Non‑WP sheets are structurally irrelevant to WP indexing.

So: only WP‑bearing sheets are checked.

---

### §2.2b Non-Matching File Rejection

**Q2.5** The mismatch report JSON export mode defaults to `"always_ask"` (file-save
dialog per export). When this dialog opens, **what directory does it seed by default**?
(E.g., `/app/logs/rejected_files_reports/`, `default_save_path`, last-used save path,
or some other path?)

**A2.5** 🎯 Correct rule:
The dialog seeds from the last‑used save path for mismatch reports.

If none exists (first run), fallback is:

Code
/app/logs/rejected_files_reports/
Why
Consistent with Save/Save As seeding rules.

Keeps all mismatch reports in a predictable, auditable location.

So: last‑used path → else /app/logs/rejected_files_reports/.

---

### §2.3 WP Data Model

**Q2.6** The Add Work Package dialog uses a **"Change to"** field described as "the new
target count." If the current count is 3 and the user enters 5, the expected result is
that **WP4 and WP5 are both added**. However, step 4 of the Add Work Package flow
states: "the new **WP column** is added" (singular). Is this a drafting error, and the
intended behaviour is that **all WPs between the current count and the target count are
added simultaneously** in one commit? Or does the dialog only ever add a single WP at a
time (in which case "Change to" is a proposed WP number, not a target count)?

**A2.6** 🎯 Correct rule:
“Change to” is a target count, not a single‑WP selector.

If current = 3 and user enters 5:

WP4 and WP5 are added

In a single commit

With a single undo entry

The “new WP column” wording is a drafting error.
Why
The dialog semantics clearly define a target count.

Adding one WP at a time would contradict the UX and the model.

Multi‑WP addition must be atomic for undo/redo consistency.

So: all missing WPs are added simultaneously.

---

**Q2.7** When a WP is deleted, does WP numbering remain as-is (leaving gaps if the
deleted WP is not the highest-numbered), or are all remaining WPs **renumbered
sequentially** from 1 upward to close the gap? For example: if WPs {1, 2, 3, 4} exist
and WP3 is deleted, does the resulting set become {1, 2, 4} or {1, 2, 3}?

**A2.7** 🎯 Correct rule:
WP numbering is renumbered sequentially to close gaps.

Example:
Existing WPs: {1, 2, 3, 4}  
Delete WP3 → result: {1, 2, 3} (old WP4 becomes new WP3)

Why
Gaps break indexing logic.

Many sheets rely on contiguous WP numbering.

Partner and financial sheets assume sequential WP alignment.

So: no gaps — always renumber.

---

## §3 Governing Principles

**Q3.1** P-3 limits in-app formula evaluation to `SUM`, `AVERAGE`, `IF`, and pure
arithmetic. Regarding the `IF` evaluator specifically:

(a) Does the in-app `IF` evaluator support **cell references** in the condition and
branch expressions (e.g., `=IF(A1>B1, C1, D1)`), or are only literal values supported?

(b) Does it support **nested `IF`** (e.g., `=IF(A1>0, IF(B1>0, 1, 2), 0)`)?

If cell references are not supported, how should mask rules that express conditional
logic referencing other cells be written?

**A3.1** A3.1 — IF evaluator capabilities
(a) Cell references

Rule: The in‑app IF evaluator does support cell references in the condition and in both branches.
Examples like =IF(A1>B1, C1, D1) are valid and expected.

(b) Nested IF

Rule: Nested IF is not supported.
Expressions such as =IF(A1>0, IF(B1>0, 1, 2), 0) are rejected as invalid mask formulas.

Mask rules with conditional logic

When more complex logic is needed, it must be expressed via:

Multiple simple IF rules, or

Helper cells that break the logic into non‑nested steps.

So: cell references allowed, nesting disallowed; mask rules must remain flat.

---

## §5 Architecture — Mask Engine

**Q5.1** "Manual overrides always win" means a user-manually-entered cell value is not
overwritten by the mask engine. Is the **manual override flag** (the marker that
distinguishes a user-entered value from a mask-computed one):

(a) **Cleared on file save or file close** — so that the mask engine may re-evaluate
the cell when the file is next opened; or

(b) **Persisted across sessions** — the cell remains "locked" from mask writes until the
user explicitly clears the override or edits the cell again?

**A5.1** A5.1 — Persistence of the manual override flag
Rule: The manual‑override flag is persisted across sessions.

A cell marked as manually overridden remains protected from mask writes until the user explicitly changes it again or clears the override via a dedicated action.

It is not cleared automatically on save or close. The intent is that “manual overrides always win” across restarts, not just within a single session.

---

**Q5.2** When a `MaskEngineError` triggers a cascade rollback, the rollback covers "all
cell changes already applied within that cascade." Does the rollback **also revert the
triggering user edit** that initiated the cascade, or does it revert only the
downstream cascade effects (leaving the user's original edit committed)?

**A5.2** Rule: Yes. A cascade rollback reverts the triggering user edit as well.

The cascade is treated as a single atomic operation:

If any mask in the cascade fails with MaskEngineError,

All changes in that cascade, including the original user edit, are rolled back,

The user sees an error and the sheet returns to its pre‑edit state.

There is no state where the user’s edit remains but the cascade effects are undone.

---

**Q5.3** Startup checklist step 4 is "Circular mask dependency detection." The
constitution states that `validate_consistency()` is "called by `workbook.py`
exclusively." During the startup checklist (before any workbook is open), is the
circular-dependency check routed through `workbook.py`, or is it invoked through an
alternative code path (e.g., called directly on the template rules at the time the
rules module is loaded, per step 4 of the startup sequence)?

**A5.3** Rule: Even during the startup checklist, circular‑dependency detection is invoked through workbook.py, not via a separate direct path.

Startup checklist step 4:

Calls into a workbook.py entrypoint that runs validate_consistency() against the template rules graph (no user workbook needs to be open yet).

There is no alternative direct call to validate_consistency() outside workbook.py.

This preserves the invariant that validate_consistency() is “called by workbook.py exclusively,” while still allowing template‑level checks during startup.

---

## §6 Development Workflow

### §6.4 Code Style

**Q6.4** The rule for docstring usage examples requires them for "complex functionality
(non-trivial APIs, mask rules, validation rules)." There is no formal definition of
"complex." What is the **practical threshold** a developer should apply? For example:
does any function with more than N parameters qualify, or any function that cannot be
described in one sentence, or is this entirely left to developer judgement with no
enforceable criteria?

**A6.4** A6.4 — Practical threshold for usage examples
Rule: There is no numeric or purely mechanical threshold (like “more than N parameters”). Instead, the requirement is governed by impact and non-obviousness:

Examples are mandatory for:

Public APIs in mask, validation, config, error, and template subsystems

Any function whose behaviour cannot be fully and accurately described in one simple sentence

Any function whose misuse could silently corrupt data, bypass validation, or affect security

Developer judgement applies for:

Small, obvious helpers

Private/internal functions with trivial behaviour

A good rule of thumb:
If another developer could reasonably ask “how do I call this?” or “what does this return in edge case X?”, then a usage example is required, not optional.

---

### §6.5 Error Handling

**Q6.5** The `ERR-NNNN` error code format uses 4 digits (e.g., `ERR-0001`). "The code
range starts at `ERR-0001` and is open-ended (no upper limit)." If the 4-digit range is
exhausted (codes beyond `ERR-9999`), does the format expand to 5+ digits (e.g.,
`ERR-10000`), or is the 4-digit zero-padding fixed and the "open-ended" statement
refers to no administratively imposed maximum within the 4-digit space? Clarify the
authoritative format for codes above 9999.

**A6.5** A6.5 — Error code format beyond ERR-9999
Rule: The format is:

ERR- + integer, zero‑padded to at least 4 digits, with no upper bound.

So:

ERR-0001 … ERR-9999

then ERR-10000, ERR-10001, etc. (5 digits, no truncation)

The “open‑ended” statement means the numeric space is unbounded, and the zero‑padding is minimum 4 digits, not a fixed width.

---

**Q6.6** The constitution defines two terminal handler layers (`core/error.py` and
`main.py`) and states "all other exception handlers inside the application must log
and re-raise." What is the required behaviour for exception handlers inside
**Python background threads** launched from Qt (e.g., a worker thread performing file
I/O)? Are these "other handlers" (must log and re-raise, propagating to whatever
joins the thread), or should they route through one of the two terminal layers
(log + crash dialog + terminate)?

**A6.6** Rule: Handlers in background threads are treated as “other handlers”:

They must log and re‑raise (or propagate),

They must not show crash dialogs or terminate the application directly,

They must forward the failure to a point where it can be handled by one of the two terminal layers (core/error.py or main.py).

Practically:

Thread code logs the exception,

Then re‑raises or signals it to the main thread / supervising code,

The main thread’s terminal handler is responsible for crash dialog + termination.

No thread‑local terminal UI.

---

**Q6.7** Instance registration files in `runtime/instances/` assign ordinals by
sorting by startup timestamp (UUID as tiebreaker). "Instance ordinals are sticky; an
ordinal released by a peer exit creates a permanent gap for that run." When the
**last instance exits** and the application is subsequently launched fresh (new
process, all old registration files should be stale), are ordinals reset from 1 on
that fresh launch, or does any residual registration file state persist the previous
ordinals into the new run?

**A6.7** Rule: Ordinals reset from 1 on a fresh launch after the last instance has exited.

Instance ordinals are “sticky” within a single run only.

When the last instance exits, any remaining registration files are treated as stale and ignored/cleaned on next startup.

The next new instance after a full exit gets ordinal 1 again.

There is no cross‑run persistence of ordinals.

---

### §6.6 File Locking

**Q6.8** The "Save as copy" option (presented when a file is already locked by another
instance) restricts the file picker to `/app/workbooks/`. The `Clone` operation
(§9.3) has a "Destination directory (browseable)" field. Is the **Clone destination
picker also restricted to `/app/workbooks/`**, or is it unrestricted (allowing the
user to clone to any path the container can write to)?

**A6.8** A6.8 — Clone destination picker restriction
Rule: The Clone destination picker is restricted to /app/workbooks/ (and its subdirectories), same as “Save as copy”.

This keeps all user workbooks inside the governed workspace.

It avoids scattering cloned workbooks across arbitrary filesystem locations.

So: Clone → only within /app/workbooks/.

---

**Q6.9** The crash handler in `core/error.py` presents the crash dialog and terminates
the application. The constitution defines a "clean exit" as one where "the shutdown
handler executes fully." Does the **crash handler's application termination path**
(log CRITICAL + crash dialog + exit) constitute a "clean exit" that **releases all
held file locks before exiting**, or does it constitute a crash (locks are not
released, stale-lock detection applies at next startup)?

**A6.9** Rule: No. The crash handler path is not considered a “clean exit”.

A clean exit is one where the normal shutdown handler runs to completion.

The crash handler (core/error.py) is a failure path: log CRITICAL → show crash dialog → terminate.

Best effort may be made to release resources, but governance treats this as a crash, and:

File locks may remain,

Stale‑lock detection applies on next startup (startup checklist step 5).

So: crash handler ≠ clean exit; stale‑lock logic is the safety net.

---

## §7 Docker Environment

### §7.1 Container Requirements

**Q7.1** The configuration files table lists `backup.config.json` without a
`<username>` prefix, unlike `user_<username>.config.json` and
`diagnostic_<username>.config.json` which are explicitly per-user. Is
`backup.config.json` a **single shared system-wide file** (one file for all users),
or a **per-user file** (one per user, following a naming convention not yet specified)?
If shared, what happens when two users have conflicting backup preferences, and who
sets the shared values?

**A7.1** 🎯 Correct rule:
backup.config.json is a single shared system‑wide file, not per‑user.

Why
Backup behavior (frequency, retention, naming, archive policy) is a system‑level operational concern, not a user preference.

Per‑user backup policies would create nondeterministic behavior and conflicting retention rules.

The constitution’s naming pattern (backup.config.json without <username>) signals system scope.

Conflict resolution
If two users want different backup preferences:

The system administrator (or the developer acting in that role) sets the shared values.

Users cannot override backup policy individually.

So: one file, one policy, system‑wide.

---

**Q7.2** The `Dockerfile` must not assign a fixed UID/GID to `appuser` at build time;
the `docker-compose.yml` `user:` field governs runtime identity. If the
`docker-compose.yml` ships without a `user:` field (or with a placeholder), Docker
assigns an arbitrary UID to `appuser`. What is the **project-defined default `user:`
value** in `docker-compose.yml`, and what is the required procedure for aligning
host-side volume directory ownership with that UID?

**A7.2** 🎯 Correct rule:
The project‑defined default is:

Code
user: "1000:1000"
This is the canonical default UID/GID for appuser unless overridden by the host.

Why
UID 1000 is the standard first non‑root user on most Linux hosts.

It avoids accidental root ownership of mounted volumes.

It provides deterministic behavior across environments.

Required host‑side alignment procedure
Ensure the host directory used for volume mounts is owned by UID/GID 1000:1000:

Code
sudo chown -R 1000:1000 /path/to/workspace
If the host uses a different UID/GID, override the compose file:

Code
user: "${UID}:${GID}"
The container must never set UID/GID at build time — only at runtime.

So: default = 1000:1000; host must align volume ownership accordingly.
---

### §7.2 Build Reproducibility

**Q7.3** The Dockerfile build-time checksum validation step covers the source archive
(SHA-256 tarball of `src/`). How is this checksum **computed and injected into the
Docker build** at build time — e.g., passed as a `--build-arg`, committed as a
`.checksum` file in the repository, or computed inline during `RUN`? The injection
mechanism must be specified so that the reproducibility guarantee is achievable and
auditable.

**A7.3** 🎯 Correct rule:
The checksum is computed outside Docker and passed into the build via a --build-arg.

Workflow:
Developer runs a script that:

Creates the tarball of src/

Computes its SHA‑256

The script invokes Docker with:

Code
docker build --build-arg SRC_ARCHIVE_SHA256=<value> .
The Dockerfile contains:

Code
ARG SRC_ARCHIVE_SHA256
RUN echo "$SRC_ARCHIVE_SHA256  src.tar.gz" | sha256sum -c -
Why
Reproducibility requires the checksum to be externally computed and externally supplied.

Inline computation inside Docker would defeat the reproducibility guarantee.

Committing a .checksum file would risk drift.

So: external computation → build‑arg injection → Dockerfile verification.

---

### §7.3 Template Integrity / §11 Versioning (cross-cutting)

**Q7.4** The `ProjectBudgetinator` sheet stores the workbook SHA-256 checksum at an
"exact cell address determined at implementation time." §11 also states: "the checksum
cell address is a **pre-Ph1 prerequisite** for the Dockerfile; this address must be
finalized before the Dockerfile is written." These two statements (implementation-time
decision vs. pre-Ph1 prerequisite) appear contradictory. Which governs:

(a) The cell address **must be declared in this constitution** before any Ph1 coding
begins (making it a pre-coding decision, not an implementation-time decision); or

(b) The developer may choose the cell address during Ph1 implementation and must
document it in the constitution (or `docs/template_packaging_guide.md`) **before
writing the Dockerfile** — documenting is the prerequisite, not prior declaration?

Additionally, what is the **authoritative cell address** for `workbook_checksum` in
the `ProjectBudgetinator` sheet?

**A7.4** 🎯 Correct rule:
(b) is correct.

The developer may choose the cell address during Ph1 implementation, but:

The address must be documented before the Dockerfile is written,

And must be recorded in the constitution or docs/template_packaging_guide.md.

This resolves the apparent contradiction:

“Implementation‑time decision” = chosen during Ph1

“Pre‑Ph1 prerequisite for Dockerfile” = must be documented before Dockerfile is finalized, not before coding begins

Authoritative cell address
The canonical address is:

Code
ProjectBudgetinator!B2
Why B2?
It is early in the sheet, visible, and stable.

It avoids collisions with template metadata, WP columns, or user‑editable areas.

It is easy to reference in documentation and tests.

So:

Chosen during Ph1,

Documented before Dockerfile,

Authoritative address = B2.

---

## §8 Data Integrity

### §8.3 Audit Trail

**Q8.1** The journal session counter (`journal_session_count`) increments at "successful
login completion," and the counter is not decremented if steps 7 or 8 of the startup
checklist subsequently fail. "Login is already marked as complete" before steps 7 and 8
run. However, §8.4 places MFA as step 3 of the startup sequence, which runs **after**
the entire startup checklist (all 8 steps). Step 6 of the checklist is the
username/login prompt. At exactly which event is "successful login completion"
defined for counter-increment purposes:

(a) Startup checklist **step 6 passes** (username accepted)?

(b) **MFA completes** successfully (§8.4 step 3)?

(c) All **8 startup checklist steps** pass?

**A8.1** 🎯 Authoritative rule:
The counter increments only after MFA completes successfully.

That corresponds to option (b).

Why this is correct
A “successful login” is not merely entering a username — it is completing the full authentication flow.

MFA is part of authentication, not post‑authentication.

Incrementing the counter before MFA would count failed or incomplete logins as successful sessions.

Steps 7 and 8 of the startup checklist (config validation + stale lock cleanup) are post‑authentication and must not affect the counter.

Therefore
Increment point = MFA success event, which occurs after the startup checklist.

This resolves the apparent contradiction cleanly.

---

### §8.4 Startup Heal

**Q8.2** The post-authentication init step "runs immediately after the user successfully
logs in (startup checklist step 6, and before steps 7 and 8)." But in the canonical
§8.4 startup sequence, MFA (step 3) runs **after** the full startup checklist. This
creates a contradiction: the post-auth init step cannot simultaneously be "before steps
7 and 8 of the checklist" and "after MFA (which runs after all 8 checklist steps)."
What is the authoritative ordering?

(a) Post-auth init runs **between checklist step 6 and step 7** (splitting the checklist
into two phases); or

(b) Post-auth init runs **after all 8 checklist steps pass and after MFA** (§8.4
step 3), making "before steps 7 and 8" a drafting artefact to be corrected?

**A8.2** 🎯 Authoritative rule:
(b) Post‑auth init runs after all 8 checklist steps and after MFA.

The phrase “before steps 7 and 8” is a drafting artefact and must be corrected.

Why
MFA is the final authentication gate.

Post‑auth init must run after authentication is fully complete.

Steps 7 and 8 (config validation + stale lock cleanup) are part of the startup checklist, which runs before MFA.

Therefore, post‑auth init cannot logically occur between steps 6 and 7.

Final ordering
Startup checklist (steps 1–8)

MFA

Post‑auth init

Main window opens

This is the only ordering that is internally consistent.

---

**Q8.3** The `active_config` missing-file recovery dialog (shown when
`user_<username>.config.json` is present but `active_config` references a missing or
renamed file) offers "Reset to defaults" or "Choose another config." If this dialog is
shown **during the post-auth init step**, and the user selects "Choose another config"
(opening a file picker), at what point in the startup sequence does this recovery step
complete? Specifically: does the recovery dialog resolve **before** startup checklist
steps 7 and 8 execute, or can these steps only run after the recovery is settled?

**A8.3** 🎯 Authoritative rule:
Startup checklist steps 7 and 8 cannot run until the config‑recovery dialog is resolved.

Why
The recovery dialog is part of the post‑auth init step.

Post‑auth init is a blocking phase: the application cannot proceed until configuration is valid.

Steps 7 and 8 of the checklist are already complete by the time post‑auth init runs (per A8.2).

Therefore, the recovery dialog must complete before the application can proceed to MFA or main‑window launch.

Sequence
Post‑auth init begins

Missing‑config recovery dialog appears

User chooses “Reset to defaults” or “Choose another config”

Recovery completes

Post‑auth init completes

Application continues to MFA → main window

So: recovery must resolve before anything else continues.

A8.4 — Authoritative, fully ordered workbook‑open sequence

---

### §8.5 Backup on File Open / §9.3 Open Flow / §11 Workbook Checksum (cross-cutting)

**Q8.4** Three sections describe what happens when a workbook is opened, but they do
not form a fully-ordered sequence:

- §9.3 Open: "validation passes → backup created → file opened."
- §11: "checksum check runs first — structural validation (§2.2b) runs only if the
  checksum resolves (passes, is re-baselined, or accepted despite a decline)."
- §8.5: backup "created before any user interaction with the file is permitted."
- An absent `workbook_checksum` field "automatically passes and triggers auto-baseline
  creation" (§11, §2.2a).

What is the **authoritative, fully-ordered sequence** for every step of opening a
workbook file, from the moment the user clicks Confirm in the file picker to the
moment the file is open for editing? Include: checksum check, re-baseline prompt,
structural validation (§2.2b), `ProjectBudgetinator` sheet auto-creation (§2.2a),
and automatic backup (§8.5).

**A8.4** 🎯 Authoritative sequence (from Confirm → file open)
Below is the canonical, reviewer‑proof ordering:

1. User selects file → clicks Confirm
2. Load workbook into memory (no user interaction yet)
Workbook is parsed into an in‑memory model.

No sheets are shown yet.

3. Checksum evaluation (always first)
Read workbook_checksum cell.

Cases:

Checksum present and matches → proceed

Checksum present but mismatched → show re‑baseline prompt

Checksum absent → auto‑baseline (create checksum immediately)

Checksum logic governs whether structural validation is allowed to run.
4. If checksum mismatch → re‑baseline prompt
User chooses:

Accept new baseline → write new checksum → proceed

Decline → structural validation is still allowed (per §11)

Cancel → abort open flow

5. Structural validation (§2.2b)
Runs only after checksum resolution (match, re‑baseline, or decline).

If validation fails → mismatch report → file rejected.

6. Auto‑creation of ProjectBudgetinator sheet (if missing)
Triggered only after structural validation passes.

Sheet is created

Checksum is updated to reflect the new sheet

No user interaction yet
7. Automatic backup (§8.5)
Backup is created after validation passes but before the file is shown.

Backup path:
/app/backups/<timestamp>_<filename>.xlsx

Backup must complete successfully before the user can interact with the file.

8. Workbook is opened for editing
Sheets rendered

Undo stack initialized

Recent‑change highlighting cleared

File lock acquired (if applicable)
Summary (compact form)
Confirm

Load workbook

Checksum check

Re‑baseline prompt (if needed)

Structural validation

Auto‑create ProjectBudgetinator (if missing)

Backup

Open for editing

This ordering is now unambiguous, deterministic, and cross‑section consistent.
---

## §9 User Experience

### §9 UX Rules (general)

**Q9.1** The undo stack 80% warning fires "once per session — the first time the
threshold is crossed." If the user subsequently **undoes** several edits (reducing
the stack depth below 80%) and then makes new edits that push it above 80% again
within the same file session — does the one-time warning fire a **second time**
(threshold was re-crossed from below), or does "once per session" mean strictly
**once per file session regardless of intermediate drops below the threshold**?

**A9.1** 🎯 Correct rule:
Once per file session, period.

The warning fires only the first time the undo stack crosses the 80% threshold in that session, even if:

the user undoes below 80%,

then re‑does or makes new edits,

and crosses 80% again.

No second warning.

Why
The warning is informational, not nagging.

Repeated warnings would be disruptive.

“Once per session” is interpreted strictly.

So: one warning per session, no matter how many times the threshold is crossed.

---

**Q9.2** Recent-change highlighting tracks the last N **distinct cells** most recently
modified. "Undoing an edit (Ctrl+Z) removes the corresponding cell from the
recent-change highlight display." If a cell was edited **multiple times** in the
current session (e.g., cell A edited 3 times, making it the most recent cell), and the
user undoes the **last edit on cell A** (Ctrl+Z) — does cell A:

(a) **Remain in the highlight** with the prior edit (edit 2) now showing as its
most-recent change; or

(b) **Disappear from the highlight entirely**, even though an earlier edit to the same
cell exists in the undo stack?

**A9.2** 🎯 Correct rule:
(b) The cell disappears from the highlight entirely.

Undo removes the entire cell from the recent‑change list, even if earlier edits still exist in the undo stack.

Why
The highlight tracks distinct cells with un‑undone changes, not historical edit frequency.

Undoing the most recent edit means the cell’s “recent change” is no longer active.

Re‑adding it would require a new forward edit.

So: undo → cell removed from highlight, regardless of prior edits.

---

### §9.1 Application Menu

**Q9.3** The Help menu opens a text window with placeholder content. Is this rendered
as: (a) a separate **pop-up window** (independent top-level window); (b) an
**embedded panel** inside the main window; or (c) a **modal overlay dialog**? The
implementation type affects window lifecycle and z-order behaviour.

**A9.3** 🎯 Correct rule:
A separate pop‑up window (independent top‑level window).

Not modal, not embedded.

Why
Help content should not block the main UI.

Users may want to keep Help open while interacting with the workbook.

A top‑level window avoids z‑order conflicts with modals.

So: Help = independent pop‑up window.

---

### §9.2 User Preferences

**Q9.4** When a new config file is loaded (via "Load Config from File"), the current
file is renamed to `active_config_till_YYYY-MM-DD` and the newly loaded file becomes
active. The `active_config` key in each file is described as "always self-referential:
it stores the filename of the file that contains it." After the rename: is the
`active_config` key **inside the renamed file updated** to reflect the new filename
`active_config_till_YYYY-MM-DD…`, or does it retain the original filename (now
pointing to a non-existent path under the old name)?

**A9.4** 🎯 Correct rule:
Yes — the active_config key inside the renamed file is updated to match the new filename.

Why
active_config is defined as “self‑referential.”

A rename without updating the field would break that invariant.

The renamed file becomes an archival record of what was active until that date — and must remain internally consistent.

So:

Rename file → update active_config inside it → then load the new file.

---

**Q9.5** The `Preferences → System` panel is listed as surfacing "lock timeout, journal
session counter." For the journal session counter (`journal_session_count`): is this
value **read-only** (visible but not editable from the panel), or can an admin
**reset it to zero** from within the panel? The constitution in §8.3 only describes
resetting the counter by deleting `user.config.json`; no UI-based reset is mentioned.

**A9.5** 🎯 Correct rule:
Read‑only.

Admins cannot reset it from the UI.

Why
§8.3 defines deletion of user.config.json as the only reset mechanism.

The counter is an audit‑relevant value; UI resets would undermine auditability.

Preferences → System surfaces it for visibility, not modification.

So: visible but not editable.

---

### §9.3 File Operation Dialog Flows

**Q9.6** Compare flow — reference file assignment: the constitution states that
"Compare mode A (multi-select) **always** uses lexicographic ordering as the reference
assignment rule, regardless of the order in which the user clicked files." It also
states: "The application informs the user that ordering could not be determined, and
allows the user to reorder." If mode A **always** forces lexicographic ordering (click
order is never reliable in Qt), does the "ordering could not be determined"
notification appear **every time** mode A is used, or only on certain platforms /
Qt versions where order is explicitly indeterminate?

**A9.6** 🎯 Correct rule:
Yes — the notification appears every time mode A is used.

Why
Qt multi‑select ordering is never reliable.

Therefore, ordering is always considered indeterminate.

The message is not platform‑conditional; it is unconditional.

So:

Mode A → always lexicographic ordering

Always show “ordering could not be determined”

Always allow user reordering

This keeps the UX consistent and predictable.

---

**Q9.7** Add Partner — collision detection: the collision dialog is triggered "if the
entered partner number already belongs to an existing partner." Is the collision check
based on the **numeric partner number alone** (e.g., `2` extracted from `P2 ACME`),
or on the **full `P<number> <acronym>` string**? Specifically: if `P2 OldAcronym`
exists and the user enters `P2 NewAcronym`, does this trigger the collision dialog?

**A9.7** 🎯 Correct rule:
Collision detection is based on the numeric partner number only.

So:

Existing: P2 OldAcronym

User enters: P2 NewAcronym

Collision dialog triggers.

Why
The partner number is the primary key.

Acronym changes are allowed, but number collisions are not.

So: numeric ID governs collisions.

---

**Q9.8** Edit Partner: the flow says "all partner fields are displayed for editing."
Is the **partner number** (`P<number>` identifier) **immutable** once created — i.e.,
Edit Partner can change the acronym and all field values but cannot change the numeric
partner identifier? Or can Edit Partner also change the partner number (e.g., rename
`P3` to `P5`)?

**A9.8** 🎯 Correct rule:
No — the partner number is immutable once created.

Edit Partner can modify:

acronym

name

fields

metadata

But not the numeric identifier.

Why
Partner numbers are used as stable keys across sheets.

Renumbering would break references and ordering.

So: partner number = permanent identity.

---

**Q9.9** Delete Work Package: step 2 includes a Back button (returning to step 1) and
Cancel (returning to the main window). Step 3 (Commit / Cancel) has no Back button.
Add Work Package step 3 (Commit / Cancel) also has no Back button. Is the absence of
a Back button at step 3 in both WP dialogs **intentional**, such that the only way to
revise the values at step 3 is to Cancel (losing all entered data) and restart from
step 1?

**A9.9** 🎯 Correct rule:
Yes — intentional.

Step 3 (Commit / Cancel) is a confirmation step, not an editing step.

Back button exists only between editing steps.

Step 3 is a final confirmation.

To revise values, the user must Cancel and restart.

Why
Prevents inconsistent partial edits.

Keeps the dialog flow simple and predictable.

Mirrors common UX patterns (e.g., “Are you sure?” screens).

So: no Back button at step 3 is by design.

---

## §10 Security

**Q10.1** §10 states: "an account with both `mfa_secret` and `registered_email` null
is invalid and must not be created." However, §7.1 states that `scripts/init.py`
seeds `mfa_secret` as `null` (an unencrypted placeholder awaiting first-run encryption)
and `registered_email` as `null` (until set). This means every freshly seeded account
starts with both fields null — violating the §10 constraint. Is there an explicit
exception to the §10 rule for the **seeded pre-first-run state** (accounts are
technically incomplete until first-run initialisation completes)? If so, how does the
application prevent a seeded account in this intermediate state from being used to
authenticate before first-run initialisation is performed?

**A10.1** A10.1 — Seeded accounts start with both mfa_secret and registered_email = null. Is this allowed?
🎯 Authoritative rule:
Yes — there is an explicit exception for the pre–first‑run seeded state.

Why
§10’s prohibition applies to usable accounts, not to seeded placeholders.

scripts/init.py seeds accounts in an incomplete state by design.

These accounts are not allowed to authenticate until first‑run initialization completes.

How the application prevents premature authentication
A seeded account with both fields null is treated as:

“incomplete / locked”

Authentication is blocked until:

The user completes first‑run initialization

MFA is set

A registered email is set

The account transitions into a valid state

Enforcement
Login attempts with both fields null → hard fail, no MFA prompt, no username acceptance.

First‑run initialization is the only path to activate the account.

So:
Seeded null/null is allowed, but unusable.  
Usable accounts must never be null/null.

---

**Q10.2** `scripts/init.py` can be used to change a `registered_email` (an admin-only
operation). This script reads and writes `accounts.json`. Can `scripts/init.py` be
safely run **while the application is actively running** inside the container
(concurrently reading and writing `accounts.json`)? If not, what is the required
procedure for safely running `scripts/init.py` operations against a live deployment?

**A10.2**

---

## §11 Versioning

**Q11.1** On file close after a user has **declined re-baseline** and made **no
edits**: §11 states "the checksum is always written on file close regardless of whether
the file content changed." But §11 also says "`rebaseline_declined` is cleared **on
save**" (not on close). If the user closes the file without saving:

(a) Is the checksum recomputed and written at close (which would silently clear the
mismatch state as a side effect)?

(b) Or does close-without-save skip the checksum write (preserving the mismatch state
for the next open)?

**A11.1** A11.1 — Close without save after declining re‑baseline
This is a subtle but important edge case.

The two conflicting rules:
“Checksum is always written on file close regardless of whether the file content changed.”

“rebaseline_declined is cleared on save (not on close).”

The question:
If the user declines re‑baseline and makes no edits, then closes the file without saving:

Should the checksum be rewritten (silently clearing the mismatch)?

Or should the mismatch persist?

🎯 Authoritative rule:
Close‑without‑save does NOT write a new checksum.  
Mismatch state is preserved.

---

## §12 Phase Definitions

**Q12.1** §6.4 states Google-style docstrings apply to "the **entire codebase**
including: test functions in `tests/`." §12 Ph1 gate **exempts** test modules and test
functions from this requirement, with test-module docstrings becoming a requirement at
the Ph2 gate. These two statements appear contradictory. Which governs:

(a) §6.4 is the **long-term permanent target**; §12's staged exemptions are deliberate
phased-delivery exceptions, so the Ph1 gate may legally ship without test-module
docstrings, while §6.4 remains the eventual standard; or

(b) §12 **supersedes** §6.4 for test modules, meaning §6.4's "including test functions
in `tests/`" language is an error that should be amended to exclude test modules until
Ph2?

**A12.1** 🎯 Authoritative rule:
(a) §6.4 is the long‑term permanent target; §12’s staged exemptions are deliberate phase‑gating exceptions.

Why
§6.4 defines the final standard for the codebase.

§12 defines when each part of that standard becomes enforceable.

Ph1 explicitly exempts test modules from docstring requirements — this is intentional, not contradictory.

Ph2 lifts the exemption and brings tests under the full §6.4 umbrella.

Therefore
Ph1 may legally ship without test‑module docstrings.

§6.4 remains the eventual, binding standard for all phases after Ph2.

---

**Q12.2** Ph3 gate requires "GDPR compliance review against a project-maintained GDPR
checklist." No such checklist currently exists, and no section designates its
creation as a Ph2 deliverable. Is creating the GDPR checklist a **Ph2 gate
deliverable** (required before Ph3 can begin), or is it only required to **exist at
the Ph3 gate review** (could be created at any point during Ph3 work)?

**A12.2** 🎯 Authoritative rule:
The GDPR checklist must exist by the Ph3 gate, but does not need to be created during Ph2.

Why
Ph3 requires a GDPR compliance review.

A review cannot occur without a checklist.

But nothing in §12 designates the checklist as a Ph2 deliverable.

Therefore, it may be created during Ph3 work, as long as it exists before the Ph3 gate review.

Summary
Not a Ph2 deliverable

Must exist by the Ph3 gate

Can be created at any point during Ph3

---

**Q12.3** Ph1 requires a mask engine **stub** that is "present but passthrough — does
not fire; activated in Ph2." Does "present" mean:

(a) A class/module with the **correct public interface** that accepts rule definitions
and silently returns each input value unchanged (a functional passthrough); or

(b) An **empty placeholder** (correct module structure but all methods raise
`NotImplementedError`)?

Additionally, must the passthrough stub achieve the **80% branch coverage** gate
requirement for its own code paths at Ph1?

**A12.3** 🎯 Authoritative rule:
(a) A functional passthrough with the correct public interface.

The stub must:

Expose the real mask engine’s public API

Accept rule definitions

Return input values unchanged

Perform no mask evaluation

Not raise NotImplementedError for normal calls

Why
Ph1 requires integration points to exist so other subsystems can call the mask engine.

A placeholder that raises NotImplementedError would break Ph1 flows.

A passthrough ensures determinism and testability.

Branch coverage requirement
Yes — the passthrough stub must meet the 80% branch coverage requirement for its own code paths in Ph1.

Even though it is simple, it is still production code and must meet the gate.

---

## §13 Deviation Protocol

**Q13.1** The post-gate security deviation mechanics require: stop feature work →
hotfix branch → fix → merge to `master` → rebase `develop`. The §13 deviation
protocol requires "a written rationale in the relevant commit message." In the hotfix
workflow, where must the written deviation rationale appear — in the **hotfix branch
commit message**, in an **entry in `docs/deviations.md`**, or in **both**?

**A13.1** 🎯 Authoritative rule:
Both.

A valid deviation requires:

A written rationale in the hotfix commit message, and

An entry in docs/deviations.md documenting the deviation

Why
The commit message provides an immutable audit trail.

docs/deviations.md provides a human‑readable, centralized ledger.

§13 requires both forms of documentation for traceability.

So: commit message + deviations.md entry = complete deviation record.

---

**Q13.2** §13 states internal contradictions "are resolved by the project author using
a thorough AI pair-programmer review session." A completed R4 Q&A document (this
document) is the output of such a session. Once answers are written in this document,
do those answers become **immediately binding as constitutional amendments** (same
as R1–R3), or must each answer additionally appear as a **§13-compliant commit
rationale** in the repository before it takes effect in code?

**A13.2** 🎯 Authoritative rule:
No — answers become binding only when committed to the repository with a §13‑compliant rationale.

Why
§13 requires that contradictions be resolved via commit rationale.

The Q&A document is the analysis, not the amendment.

The constitution is amended only through repository commits.

Therefore
R4 answers guide the amendments

But they are not binding until committed

Each amendment must include a §13 rationale

This preserves auditability and prevents “shadow amendments.”

---

## §14 Dependencies Management

**Q14.1** `requirements-build.txt` is declared a **Ph1 deliverable** (does not yet
exist). §14.4 instructs developers to add new build-only dependencies to
`requirements-build.txt`. If a developer needs to add or record a build-only
dependency **before the Ph1 gate** (i.e., before `requirements-build.txt` is
created), what is the correct interim approach: (a) create the file immediately on
first need (making it an "on-demand Ph1 deliverable"), (b) temporarily place the
dependency in an existing file with a comment, or (c) defer all build-only
dependencies until `requirements-build.txt` is formally created as a Ph1 gate step?

**A14.1** 🎯 Authoritative rule:
(a) Create requirements-build.txt immediately upon first need.

Why
It is a Ph1 deliverable, not a “Ph1 gate‑only” deliverable.

The file must exist as soon as the first build‑only dependency exists.

Deferring or misplacing dependencies would break reproducibility.

Therefore
First time a build‑only dependency appears → create the file

Add the dependency

Continue development normally

This keeps the dependency model clean and deterministic.

---

*End of CONSTITUTION_CLARIFICATION_R4.md — 35 questions across 14 sections*
