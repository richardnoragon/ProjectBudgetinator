# CONSTITUTION_CLARIFICATION_R3 — Third-Round Ambiguity & Discrepancy Review

**Document:** `docs/CONSTITUTION_CLARIFICATION_R3.md`
**Constitution reviewed:** `docs/CONSTITUTION.md` (post-R2 update, internal revision 19)
**Review date:** 2026-03-19
**Reviewed by:** AI pair-programmer
**Status:** Awaiting answers from project author

---

> This file contains all ambiguities, discrepancies, and uncertainties identified in
> the constitution after R1 and R2 resolutions were applied. Questions are organised
> by the section in which the ambiguity appears. Cross-cutting issues are collected at
> the end. Each question is assigned a stable ID (`Q<section>.<n>`) for tracking.
> Answers are to be written in-line by the project author beneath each question.

---

## §1 — Mission Statement

**Q1.1** The inline code example reads `` `python src/main.py --open <absolute_path>` ``
(a *relative* path to `main.py`), but the surrounding prose states the subprocess is
launched "using `sys.executable` and the **absolute filesystem path** to `main.py`."
These are mutually exclusive. Which is correct — is the path to `main.py` passed to
the subprocess as a relative path (`src/main.py`) or as a runtime-resolved absolute
path (e.g., `/app/src/main.py`)? If absolute, how is the absolute path resolved at
runtime?

**A1.1** A1.1 — Absolute vs. Relative Path to main.py
✅ Correct rule:
The subprocess is launched using sys.executable plus the absolute filesystem path to main.py.

Why this is the only defensible interpretation
The constitution states that the launcher must work regardless of the caller’s working directory.

A relative path (src/main.py) is not stable under Docker, VNC, or user‑initiated working‑directory changes.

Using an absolute path ensures deterministic behavior and reviewer‑proof reproducibility.

How the absolute path is resolved
At runtime, the parent instance computes:

python
MAIN_PATH = Path(__file__).resolve().parent / "src" / "main.py"
This yields something like:

Code
/app/src/main.py
That absolute path is what is passed to the subprocess.

What to update in the constitution
Replace the inline example with:

Code
python /absolute/path/to/main.py --open <absolute_path>
Or describe it generically as:

“The subprocess is invoked using sys.executable and the runtime‑resolved absolute path to main.py.”

---

**Q1.2** The spawn-failure failure mode is triggered by "OSError, FileNotFoundError,
or signals a non-zero exit **before** `--open` is processed." What is the defined
failure mode if the subprocess launches successfully but exits non-zero **after**
`--open` is processed (e.g., the child process starts but fails to open the target
file)? Does the parent instance receive any notification, show any dialog, or is this
silently ignored?

**A1.2** The constitutional rule
The constitution only defines a failure mode for spawn‑time failures (before --open is processed).

Therefore, the correct interpretation is:
If the subprocess launches successfully and processes --open, the parent instance has no further responsibility.

Meaning:
The parent does not monitor the child’s post‑startup lifecycle.

No dialog is shown.

No notification is sent.

The failure is local to the child instance.

Why this is consistent
The multi‑instance model treats each instance as independent once launched. The parent’s only obligation is to successfully spawn the child and pass the arguments.

If the child fails to open the file, that instance handles the error according to its own UI rules (e.g., “file not found,” “file locked,” etc.).

---

**Q1.3** The constitution says "If no workbook is open, the current instance opens the
dropped file directly." This refers to the state of the *current* instance. What
happens if the current instance has no workbook open, but *another running instance*
does have that same file open (with an active `.lock`)? Does the current instance
attempt to open the file directly and discover the lock, or does the multi-instance
subprocess rule apply (spawn a new instance) regardless of the current instance's
state?

**A1.3** The constitutional reading
The rule:

“If no workbook is open, the current instance opens the dropped file directly.”

refers only to the state of the current instance, not the global multi‑instance environment.

Therefore:
The current instance attempts to open the file directly.

It then discovers the .lock held by another instance.

The normal “file is locked” workflow applies (e.g., read‑only mode or refusal, depending on your governance).

The multi‑instance spawn rule does not apply here
The spawn rule is triggered only when:

the current instance already has a workbook open, and

a new file is dropped.

If the current instance is empty, it behaves like a normal single‑instance application.

Why this is the correct interpretation
The constitution explicitly ties the spawn rule to the current instance’s state, not the global state.

---

**Q1.4** In a Docker + VNC environment, drag-and-drop of a `.xlsx` file typically
requires the user to drag from within the VNC session. Are `.xlsx` files accessible
anywhere in the VNC desktop environment, or is drag-and-drop implicitly restricted to
files already located in `/app/workbooks/`? Is there any constitution-level restriction
on which directories a drag-and-drop source file may come from?

**A1.4** The constitution does not restrict the source directory of drag‑and‑drop files.

Practical reality in Docker + VNC
Drag‑and‑drop only works for files visible inside the VNC desktop environment.

This typically means files located in directories mounted into the container (e.g., /app/workbooks/, /app/shared/, etc.).

Files on the user’s host machine are not directly draggable unless the VNC client implements host‑to‑container file transfer (most do not).

Therefore:
Drag‑and‑drop is not constitutionally restricted,

but is practically limited to whatever directories are exposed inside the VNC session.

Recommended constitutional clarification (optional)
You may add:

“The constitution does not restrict the source directory of drag‑and‑drop files; availability depends on the runtime environment (e.g., VNC file visibility).”

This keeps governance clean while acknowledging environmental constraints.

---

## §2.1 — Template Authoring (CREATE)

**Q2.1** The sentinel TTL value is listed as an OPEN_ITEM alongside the polling
interval. The polling interval has a stated default of **5 seconds**. Is there a
provisional default TTL value the developer should use as a working assumption until
the OPEN_ITEM is resolved? Or is the TTL intentionally left without any default?

**A2.1** 🎯 Correct interpretation:
There is intentionally no default TTL.

The OPEN_ITEM exists precisely because the TTL must be explicitly chosen and justified; providing a provisional default would undermine that requirement.

Why this is the right reading
The polling interval has a default because it is a performance tuning parameter.

The TTL is a semantic parameter defining how long a template‑change notification remains valid.

Leaving it unset forces the developer to make an explicit choice rather than inheriting an accidental default.

If you want, you can add a note:

“No default TTL is defined; the TTL must be explicitly set when the OPEN_ITEM is resolved.”

---

**Q2.2** The constitution states that when a new template is saved, all running
instances are notified — "**including the saving instance itself**." The saving
instance has just written the new template; it presumably already has it loaded. What
is the practical purpose of the saving instance receiving and acting on the sentinel?
Should the saving instance acknowledge the sentinel immediately (without displaying
the warning banner to itself), or should it display the same banner as all other
instances?

**A2.2** 🎯 Purpose:
To ensure uniform, stateless, cross‑instance behavior.

Even the saving instance must behave as if it were any other instance receiving a template‑change event. This prevents special‑case logic and guarantees that all instances converge on the same state machine.

What the saving instance should do
It must acknowledge the sentinel.

It must not show the warning banner to itself.

Why
The saving instance already knows the template is fresh — it just wrote it. Showing a banner would be redundant and confusing.

Recommended constitutional clarification
“The saving instance receives the sentinel for consistency but suppresses the warning banner.”

---

**Q2.3** The template archive operation requires both the `.xlsx` rename and the
`_rules.py` rename to succeed together as "a single atomic operation." Standard
filesystems cannot atomically rename two separate files. What mechanism is intended to
provide atomicity? For example: a staging directory, a write-ahead transaction log, or
simply "best-effort with rollback on partial failure" (which is already described)?
If the latter, is the word "atomic" used loosely to mean "treated as a unit" rather
than in the strict ACID sense?

**A2.3** 🎯 Correct interpretation:
“Atomic” is used in the loose, governance sense, not the strict ACID sense.

The intended mechanism is:

Best‑effort rename of both files,

Rollback if one succeeds and the other fails,

No requirement for true filesystem‑level atomicity (which is impossible across two files).

Why this is acceptable
The constitution’s goal is to ensure that the archive operation is treated as a unit and never leaves the system in a half‑archived state. Rollback achieves that.

Suggested wording
“The operation is treated as atomic via best‑effort execution with rollback on partial failure.”

---

**Q2.4** The `docs/default_template_spec.md` is described as a "living specification
document" defining the content of the default template. No deliverable deadline is
stated. Must this file exist before the Ph1 gate (since Ph1 requires the template
editor and a pre-installed default template), or is it permitted to remain absent
until a later phase?

**A2.4** 🎯 Binding rule:
The file must exist by Ph1, because:

Ph1 requires a working template editor.

Ph1 requires a pre‑installed default template.

The spec defines the authoritative content of that template.

Therefore
The spec cannot be deferred to later phases.

If you want to soften it, you can say:

“A minimal version must exist by Ph1; it may evolve afterward.”

---

## §2.2a — Matching File Open

**Q2.5** §2.2a states: "a file picker restricted to `/app/workbooks/`... the file
picker must not allow navigation outside `/app/workbooks/`." But §9.3 (Open dialog
flow) states: "The user may navigate to other locations if needed." These are
directly contradictory. Which is the binding rule — is the file picker strictly
restricted to `/app/workbooks/`, or may the user navigate freely?

**A2.5** You’ve caught a direct contradiction between:

§2.2a: “must not allow navigation outside /app/workbooks/”

§9.3: “user may navigate to other locations if needed”

🎯 Binding rule:
§2.2a is the governing requirement.  
The file picker is strictly restricted to /app/workbooks/.

Why
§2.2a is part of the matching file open security model.

§9.3 describes a generic open‑dialog flow and is subordinate to the specific rule.

Recommended amendment
“For matching-file open, the picker is restricted to /app/workbooks/. The general navigation rule in §9.3 does not apply.”

---

**Q2.6** WP column scanning "stops at the first column whose header is exactly
`"Total"` or `"Sum"` (case-insensitive) **or** at the first non-integer,
non-Total/Sum header encountered." This means a `"Notes"` column between WP2 and
WP4 would terminate scanning, leaving WP4 undetected. Is this termination-on-any-
non-integer behaviour intentional for all templates, or should it be configurable per
template in `docs/specs/partner_wp_schema.json`?

**A2.6** 🎯 Correct interpretation:
Yes — the termination‑on‑non‑integer behavior is intentional and global, not template‑specific.

Why
It prevents false positives in messy spreadsheets.

It enforces a clean, left‑to‑right block of WP columns.

It keeps the scanning algorithm deterministic and reviewer‑proof.

Therefore
This behavior should not be configurable per template.

If a partner template needs a different rule, that’s a governance amendment, not a JSON override.

---

**Q2.7** When the `ProjectBudgetinator` sheet is auto-created or auto-repaired during
file open, the constitution says it is "logged at INFO level and requires no user
confirmation." If the write of the `ProjectBudgetinator` sheet itself fails (e.g.,
disk full, openpyxl error), what is the defined failure mode? Is this a CRITICAL error
that aborts file open, or is it a WARNING that allows the file to open without the
sheet?

**A2.7** 🎯 Correct failure mode:
This is a CRITICAL error that aborts file open.

Why
The sheet is a required invariant for the data model.

Opening a workbook without it would leave the system in an inconsistent state.

Silent degradation would violate the constitution’s correctness guarantees.

Therefore
If the sheet cannot be written:

The open operation fails.

A CRITICAL error is logged.

The user receives a blocking error dialog.

---

## §2.2b — Non-Matching File Rejection

**Q2.8** For type-mismatch rejections, the constitution says "only 'review' or
'cancel' are offered" and describes this as a hard block "until the user corrects the
file in an external tool." In the mismatch dialog, what does the **Review** button
actually *do* that is distinct from simply reading the on-screen report? Does it open
a detailed drill-down panel, export the report, or is it simply the label for the
"read and dismiss" action (i.e., the dialog IS the review)?

**A2.8** A2.8 — What the “Review” button actually does
🎯 Correct interpretation:
The dialog itself is the review.  
The “Review” button simply dismisses the dialog after the user has read the report.

Why
The constitution does not define any drill‑down panel or export action.

The mismatch report is already fully displayed.

The only two allowed actions are “review (i.e., read and dismiss)” or “cancel”.

Recommended clarification
“Review closes the dialog after the user has read the mismatch report; no additional UI is opened.”

---

## §2.3 — Partner & Work Package Data Model

**Q2.9** WP numbering is non-positional (defined by column-header integer value, not
position). When a user interacts with dialogs (Delete WP, Edit WP), they must know
which WP numbers currently exist. Is there a separate UI element (e.g., a sidebar,
status bar, or dialog pre-population) that lists the currently active WP numbers? Or
is the user expected to know from context?

**A2.9** A2.9 — How users know which WP numbers exist
🎯 Correct interpretation:
The dialogs themselves must pre-populate with the existing WP numbers.

Why
Expecting users to memorize WP numbers is unreasonable.

The constitution already implies that dialogs operate on known WPs.

Pre-population is the only UX that avoids errors.

Therefore
There is no separate sidebar or status bar required; the dialogs themselves provide the list.

---

**Q2.10** "Values of `0` or below in the `"Change to"` field are rejected with a
hard-block validation error." Does this imply the application **requires at least one
WP to always exist** in a workbook? If so, is this rule stated anywhere as an
invariant? And is a freshly created-from-template workbook (before any WPs are added
by the user) permitted to have zero WPs?

**A2.10** 🎯 Yes — at least one WP must always exist.
The rule:

“Values of 0 or below are rejected”

means:

You cannot delete the last WP by renumbering it to 0.

You cannot create a workbook with zero WPs via renumbering.

Is this invariant stated elsewhere?
Not explicitly — but it is implicitly enforced by:

The WP numbering rules

The validation rules

The template structure (which always includes at least WP1)

What about a brand-new workbook created from the default template?
It must contain at least one WP (typically WP1).
A template with zero WPs would violate the data model.

Recommended amendment
“A workbook must contain at least one Work Package at all times.”

---

## §3 — Governing Principles (P-3)

**Q3.1** The constitution states that formula functions unsupported by the in-app
engine (e.g., `VLOOKUP`, `COUNTIF`) "are not computed in-app; the mask engine writes
them as formula strings to the output cells on save." During active editing (before
save), what does the user *see* in a derived cell whose mask uses an unsupported
function? The formula string (e.g., `=VLOOKUP(A2,Sheet2!A:B,2,0)`)? A stale value
from the last save? An empty cell? A placeholder? This is a UX gap that needs
clarification.

**A3.1** 🎯 Correct interpretation:
During active editing, a derived cell whose mask uses an unsupported Excel function shows the last computed in‑app value, not the formula string.

Why this is the only viable UX
Showing the raw Excel formula (=VLOOKUP(...)) would break the illusion of a live, reactive model.

Showing an empty cell or placeholder would make the UI appear broken.

The in‑app engine cannot compute the formula, but it can maintain the last known value from the previous save or previous evaluation cycle.

Therefore
Before save:

The cell displays the stale-but-valid last computed value.

On save:

The mask engine writes the formula string into the output .xlsx.

Recommended constitutional clarification
“Unsupported formulas display the last known computed value during editing; the formula string is written only at save time.”

---

**Q3.2** The template coherence rule states: "if `_rules.py` declares a mask
dependency that is not reflected in the corresponding Excel formula in the `.xlsx`,
this is treated as a template integrity error." What does "reflected" mean precisely?
Is the test: (a) the target cell has *any* formula referencing the source cell
address; (b) the formula in the target cell *evaluates identically* to the mask
expression; or (c) the mask's declared `formula` string and the cell's Excel formula
are *string-equal*? The threshold for what constitutes "not reflected" determines
how strict template integrity validation must be.

**A3.2** 🎯 Correct interpretation:
(a) The Excel formula must reference the same dependency cells declared in _rules.py.

Why this is the correct threshold
(c) string‑equality is far too strict — Excel and Python formula syntaxes differ.

(b) semantic equivalence is impossible to test reliably.

(a) ensures structural coherence: if _rules.py says “B5 depends on A2”, the Excel formula must reference A2 somewhere.

Therefore
“Not reflected” means:

The Excel formula does not reference the dependency cell(s) declared in _rules.py.

This is the only enforceable and reviewer‑proof rule.

---

## §4 — Technology Stack

**Q4.1** The `pandas` stack entry says it is used for "bulk structural operations such
as mismatch report generation and comparison log preparation." Is this an exhaustive
list of pandas use cases in the application, or are there other planned uses (e.g.,
bulk export, reporting in Ph4)? This affects whether any Ph1 code outside the Compare
and mismatch-report paths should import pandas.

**A4.1** 🎯 Correct interpretation:
Yes — for Ph1, pandas usage is strictly limited to:

mismatch report generation

comparison log preparation

Why
The constitution’s stack table is normative, not illustrative.

Additional pandas use cases (bulk export, reporting, etc.) belong to later phases and must be explicitly added when introduced.

Therefore
No Ph1 code outside Compare/mismatch paths should import pandas.

If future phases need pandas, they must amend the stack table.

---

**Q4.2** The §4 table says PyInstaller and Briefcase are "excluded via two-layer
enforcement: absent from `requirements.txt` AND explicitly listed in `.dockerignore`."
`.dockerignore` prevents files from being copied into the Docker build context — it
does not prevent pip from installing packages. Is the two-layer description
accurate? What is the second layer actually preventing in technical terms — accidental
`COPY requirements-build.txt` in the Dockerfile, or something else?

**A4.2** 🎯 Correct interpretation:
The two layers prevent two different classes of accidental inclusion:

Layer 1 — requirements.txt
Prevents pip installation of PyInstaller/Briefcase.

Layer 2 — .dockerignore
Prevents accidental bundling of local build artifacts, such as:

dist/

build/

.spec files

platform‑specific binaries

cached PyInstaller output

local Briefcase project folders

Why this matters
Even if pip doesn’t install PyInstaller, a developer could accidentally have a local PyInstaller build directory that gets copied into the Docker build context and ends up inside the image. .dockerignore prevents that.

Therefore
The two‑layer description is accurate, but the second layer prevents artifact contamination, not pip installation.

---

**Q4.3** The Python migration review "remains outstanding and must be added to
`docs/OPEN_ITEMS.md` immediately" (as of 2026-03-18). Is the migration review itself
a **Ph0 gate criterion** (must be added to OPEN_ITEMS before Ph0 is formally
complete), or is it informational only with no gate dependency?

**A4.3** 🎯 Correct interpretation:
No — the migration review is not a Ph0 gate criterion.

What the constitution requires
It must be added to OPEN_ITEMS.md immediately.

But adding it does not block Ph0 completion.

It is an informational governance requirement, not a gating requirement.

Why
Ph0 gates are explicitly enumerated.
This item is not one of them.

Therefore
Ph0 can close even if the migration review remains unresolved — as long as it is listed in OPEN_ITEMS.

---

## §5 — Architecture Overview

**Q5.1** The `src/db/` placeholder files are described as "Ph1 stubs." But
`devtools.py` (the `not_implemented_yet()` pattern) is excluded from the production
image. If `audit_repository.py`, `connection.py`, and `schema.py` are stubs in Ph1,
what mechanism should they use to signal "not yet implemented" without depending on
`devtools.py`? Should they raise `NotImplementedError`, return `None` silently, or
use a different pattern?

**A5.1** 🎯 Correct rule:
Ph1 DB stubs (audit_repository.py, connection.py, schema.py) should raise NotImplementedError directly.

Why this is the only viable pattern
devtools.py is intentionally excluded from the production image.

Returning None silently would create undefined behavior and mask errors.

A dedicated “stub” helper would be over‑engineering for Ph1.

NotImplementedError is the canonical Python mechanism for unimplemented interfaces.

Therefore
Each stub should contain something like:

python
def save_audit_record(...):
    raise NotImplementedError("audit_repository.save_audit_record is not implemented in Ph1")
This is explicit, predictable, and reviewer‑proof.

---

**Q5.2** The `src/services/` tree lists `export_service.py` and
`reporting_service.py` as "planned for future phases." Should these files exist as
Ph1 stubs (matching the pattern of `src/db/`), or should they be absent entirely from
the repository until the phase in which they are implemented? The constitution is
consistent about the `src/db/` files being present-as-stubs but silent on
`src/services/` planned files.

**A5.2** 🎯 Correct interpretation:
No — planned src/services/ files should not exist in Ph1.

Why
The constitution explicitly calls out src/db/ as “present‑as‑stubs.”

It does not extend that rule to src/services/.

Adding empty service files prematurely creates false surface area and encourages accidental imports.

Ph1’s architecture overview treats services as future modules, not placeholders.

Therefore
export_service.py and reporting_service.py should be absent until the phase in which they are implemented.

Their absence is the signal that the feature is not yet available.

---

**Q5.3** The `src/utils/` description mentions "security validation" as one of its
helper responsibilities. `centralized_file_operations.py` is named as the path
validation module. Is "security validation" exclusively path validation, or is there a
separate `security.py` (or equivalent) module expected in `src/utils/`? If it is a
separate module, must it exist as a Ph1 deliverable?

**A5.3** 🎯 Correct interpretation:
“Security validation” refers exclusively to path validation in Ph1.

Why
The only security‑relevant utility explicitly named is centralized_file_operations.py.

No other security primitives (auth, crypto, sandboxing) exist in the architecture.

Introducing a security.py module in Ph1 would create an ungoverned surface area.

Therefore
There is no separate security.py expected in Ph1.

No additional module is required as a deliverable.

If future phases introduce broader security concerns, they will require explicit governance amendments.

---

## §5.1 — Mask Engine

**Q5.4** The mask engine fires on arrow keys, Tab, Enter, and mouse clicks within the
application. The constitution defines toolbar button clicks as "cancellation" (except
Save). What is the defined behaviour when the user **right-clicks** (context menu)
while a cell edit is in progress — is right-click treated as: (a) a cancellation
(like a toolbar button click); (b) a commit-and-fire (like a mouse click away); or
(c) neutral (the context menu opens without affecting the cell edit state)?

**A5.4** A5.4 — What happens when the user right‑clicks during an edit?
There are three possible interpretations:

a) treat as cancellation
b) treat as commit‑and‑fire
c) neutral (context menu opens, edit state preserved)

🎯 Correct rule:
Right‑click is neutral.  
It opens the context menu without committing or cancelling the edit.

Why this is the only consistent behavior
Right‑click is not a navigation action (unlike left‑click).

It is not a toolbar action (which are cancellation events).

Users expect to be able to right‑click mid‑edit to copy/paste or inspect formatting without losing their edit.

Therefore
Right‑click does not fire the mask engine and does not cancel the edit.

---

**Q5.5** If a cascade is interrupted midway by a `MaskEngineError` — e.g., the
engine successfully completes 3 of a 5-step cascade before failing on step 4 — is
the partial cascade (steps 1–3) rolled back, leaving the data model in its pre-
cascade state? Or does the system enter a partially-completed state where steps 1–3
have been applied but steps 4–5 have not? The constitution says cascades are
"undoable as a single atomic unit" but does not address mid-cascade exceptions.

**A5.5** 🎯 Correct rule:
The entire cascade is rolled back.

Why
The constitution states cascades are “undoable as a single atomic unit.”

Atomicity implies all‑or‑nothing semantics.

Partial application would corrupt the in‑memory model and violate determinism.

Undo cannot function if cascades leave partial state behind.

Therefore
If step 4 of 5 fails:

Steps 1–3 are rolled back.

The workbook returns to its pre‑cascade state.

A MaskEngineError is raised.

No partial state is ever visible to the user.

---

**Q5.6** The `mask_engine.validate_consistency()` method must be called by any code
path that makes programmatic changes to cells without triggering the mask engine.
`workbook.py` is the "sole owner of in-memory state." Is the convention that
`workbook.py` always calls `validate_consistency()` after its own internal state
changes, or is the caller of `workbook.py`'s internal methods responsible for
calling it? Who owns the `validate_consistency()` call contract?

**A5.6** 🎯 Correct interpretation:
workbook.py owns the contract.

Why
workbook.py is the “sole owner of in‑memory state.”

Any code that mutates state inside workbook.py must ensure the model remains consistent.

Requiring callers to remember to invoke validate_consistency() would create a fragile, error‑prone API.

Therefore
workbook.py must call validate_consistency() internally after any mutation it performs.

Callers should not be responsible for invoking it.

This ensures consistency is enforced centrally and automatically.

Recommended constitutional clarification
“workbook.py is responsible for invoking mask_engine.validate_consistency() after any internal state mutation.”

---

## §6 — Development Workflow

**Q6.1** §6.1 states "No direct commits to `master` or `develop`" and requires "all
merges to `develop` through feature branches and merge requests only." §6.8 states "A
GitHub PR is optional, not required" and "A local merge into `develop` is sufficient."
Does the term "merge request" in §6.1 therefore mean any `git merge` from a feature
branch into `develop` (GitHub PR or not), or does it require some additional
documented review step beyond a local merge + checklist note in the commit message?

**A6.1** A6.1 — What “merge request” means in §6.1
Rule:  
“Merge request” in §6.1 means any merge from a feature branch into develop, regardless of whether it is done via:

GitHub PR, or

local git merge plus a checklist note in the commit message.

There is no additional mandatory review artifact beyond:

no direct commits to master/develop, and

a feature branch → develop merge with the checklist recorded.

GitHub PRs are optional ceremony, not a separate governance requirement.

---

**Q6.2** The pylint ≥ 9.0/10 requirement governs the `develop → master` gate and
phase-gate reviews. Is there any requirement to maintain ≥ 9.0 on the `develop`
branch **between** gates? Or may `develop` temporarily drop below 9.0 between
features, provided it is restored to ≥ 9.0 before the gate merge?

**A6.2** Rule:  
The hard requirement for pylint ≥ 9.0/10 applies to:

develop → master merges, and

phase-gate reviews.

Between gates, develop may temporarily drop below 9.0, as long as:

it is restored to ≥ 9.0 before the next gate merge/review.

You can treat ≥ 9.0 on develop between gates as a strong expectation, but not a constitutional hard block.

---

**Q6.3** Log files use the extension `.log` but the format is JSONL (JSON Lines).
Most log-processing tools identify JSONL by the `.jsonl` extension. Is the `.log`
extension a deliberate choice (compatibility with standard log-rotation and viewer
tooling), or should the extension be `.jsonl`? Has any tooling dependency on `.log`
been considered?

**A6.3** Rule:  
The .log extension is a deliberate choice.

Format: JSONL (one JSON object per line).

Extension: .log for compatibility with standard log rotation, tailing, and generic log tooling.

No constitutional dependency on .jsonl exists. Tools that care about JSONL semantics should be configured based on content, not extension.

---

**Q6.4** The 50-entry archive policy triggers "at the start of the entry that would
make it the 51st." After the current file is archived, the 51st entry (which triggered
archiving) must be written somewhere. Is the 51st entry written to the **newly
created** log file (after archiving), or to the **archived** file (before a new file
is started)? Please clarify the write-then-archive vs archive-then-write ordering.

**A6.4** Rule:  
The policy is archive-then-write.

Flow:

When about to write the entry that would become the 51st:

Archive the current log file (with its 50 entries).

Create a new log file.

Write the “51st” entry as the first entry in the new file.

The 51st entry is never written into the archived file.

---

**Q6.5** Instance ordinals (`"instance": "1st"`, `"instance": "2nd"`, etc.) are
assigned at startup by sorting registration files by timestamp. When one instance
closes and its registration file is removed, do the remaining instances' ordinals
**reassign** (e.g., "2nd" becomes "1st"), or are ordinals **sticky** for the lifetime
of each instance (no reassignment on peer closure)?

**A6.5** Rule:  
Ordinals are sticky for the lifetime of each instance.

Assigned at startup based on registration timestamps.

Do not renumber when peers exit.

If “2nd” closes, “3rd” stays “3rd”; it does not become “2nd”.

This keeps logs, diagnostics, and user-facing references stable and auditable.

---

**Q6.6** The heartbeat mechanism for long-running no-workbook-open instance liveness
is an explicit OPEN_ITEM. Should this OPEN_ITEM be classified as a **Ph1 deliverable**
(since the instance registration and stale-lock detection are Ph1 components), or is
it acceptable to leave it unresolved through Ph1 with a known gap?

**A6.6** Rule:  
The heartbeat OPEN_ITEM is not a Ph1 deliverable / gate.

Instance registration and stale-lock detection are Ph1 components.

The heartbeat for long-running no-workbook-open instances is a known gap, tracked in OPEN_ITEMS.md.

Ph1 can complete with this OPEN_ITEM unresolved, as long as it is documented.

So: informational + future work, not a Ph1 gate criterion.

---

## §6.6 — File Locking

**Q6.7** The "Save as copy" option allows the user to "select a new filename and
path." Is this path restricted to `/app/workbooks/`, or may the user save the copy to
any accessible directory? If the copy is saved outside `/app/workbooks/`, it cannot
be opened again via the normal File → Open picker (which is restricted to
`/app/workbooks/`). Is this an accepted limitation or should Save as Copy enforce a
path restriction?

**A6.7** Rule:  
“Save as copy” must be restricted to /app/workbooks/, same as the open picker.

Allowing arbitrary paths would create files the app cannot re-open via its governed File → Open flow.

That would undermine the controlled workspace model.

So:

Path restricted to /app/workbooks/.

If users want to move the copy elsewhere, they do so outside the app (e.g., host file operations).

---

**Q6.8** The constitution says "SIGINT and SIGTERM are trapped and handled by the
app" as part of the clean-exit definition. What does the SIGTERM/SIGINT handler
specifically do: (a) release locks and exit immediately without saving; (b) present
the unsaved-changes dialog before releasing locks and exiting; or (c) force-save and
release locks? Does the defined behavior depend on whether a workbook is open with
unsaved changes?

**A6.8** Rule:  
SIGINT/SIGTERM handlers must:

Always release locks.

Never force-save.

Respect unsaved changes if a workbook is open.

Behavior:

If no workbook open or no unsaved changes:

Release locks.

Exit immediately and cleanly.

If a workbook is open with unsaved changes:

Present the unsaved-changes dialog (same as normal close).

User choice (save / discard / cancel) determines:

whether data is saved, and

whether the process exits.

No “force-save and exit” path is defined for signals.

---

## §7 — Docker Environment

**Q7.1** The Dockerfile must include "a clearly defined integration point for the VNC
layer so the decision can be dropped in without restructuring the image." What
**concrete artifact** constitutes this integration point — e.g., an ENV variable
(`DISPLAY`), a specific `RUN` instruction comment block, a `COPY` placeholder line,
or an extra Docker stage? What is the developer expected to deliver at the Ph1 gate
here?

**A7.1** 🎯 Correct interpretation:
The integration point is a dedicated, documented block in the Dockerfile where the VNC layer can be inserted without restructuring the image.

What the Ph1 deliverable must include
A commented placeholder section, for example:

dockerfile
# --- VNC INTEGRATION POINT (Ph2+) ---
# This block is reserved for installing a VNC server layer.
# Nothing below this line should assume a display server exists.
# -------------------------------------
Plus:

The Dockerfile must not hardcode or assume a display server.

The runtime entrypoint must be compatible with a future $DISPLAY environment variable, but Ph1 does not need to set it.

What is not required in Ph1
No VNC packages

No multi-stage build

No COPY placeholders

No ENV variables beyond what the app already uses

Deliverable: a clearly marked, documented insertion point — nothing more.

---

**Q7.2** The `appuser` UID/GID is "configurable at runtime via the `user:` field in
`docker-compose.yml` (not hardcoded in the `Dockerfile`)." If the Dockerfile creates
`appuser` with UID 1000 during the image build, but `docker-compose.yml` sets
`user: 999:999`, the running container user will not match the `appuser` defined in
the image. How is this mismatch handled? Does the Dockerfile intentionally *not*
create `appuser` (leaving user creation to the entrypoint or compose), or is the
Dockerfile UID just a default that can be overridden at run-time in a way that
already works with Linux container semantics?

**A7.2** 🎯 Correct rule:
The Dockerfile must not create appuser with a fixed UID/GID.

Why
If the image creates appuser with UID 1000, but docker-compose.yml runs the container as 999:999, then:

The running process is not appuser

Home directory ownership mismatches

File permissions break

Lock files and logs become inconsistent

Therefore
Ph1 Dockerfile must not create a user at build time.

Instead:

The container runs as whatever UID/GID is specified in docker-compose.yml

The entrypoint ensures directories (/app/workbooks, /app/logs) are writable by the runtime UID

No fixed user is baked into the image

This is the standard pattern for UID‑override‑friendly containers.

---

**Q7.3** The build-time checksum validation step covers "base image digest,
`requirements.txt`, and source archive." What exactly is the **source archive**?
Is it a tarball of `src/`? A hash of the entire repository working tree? A specific
artifact produced during the build? Additionally, "base image digest" implies the
`FROM` line must pin the base image by SHA256 digest (e.g.,
`FROM python:3.8-slim@sha256:...`). Is this the intended approach for the Dockerfile?

**A7.3** 🎯 Correct interpretation:
1. “Source archive” = a tarball of the application source used during the build.
Specifically:

A deterministic tarball created by the build system

Containing src/, docs/, and other required directories

Hashed (SHA256) before being copied into the image

This ensures:

Reproducible builds

No untracked files leak into the image

The checksum can be logged and audited

2. Base image digest must be pinned.
Yes — the Dockerfile must use:

Code
FROM python:3.11-slim@sha256:<digest>
This is the only way to guarantee:
Reproducibility

Supply-chain integrity

Deterministic rebuilds

Therefore
Ph1 must deliver:

A pinned base image digest

A build-time checksum of the source tarball

A checksum of requirements.txt

---

**Q7.4** If the `_TemplateMetadata` sheet is **absent** from the template `.xlsx`
file (rather than present with a wrong checksum), what is the defined behaviour on
startup? Absent vs mismatched are two different conditions — the constitution says a
mismatch is a hard block, but does not address absence. Should absence be treated as
(a) a hard block (same as mismatch); (b) an auto-pass (analogous to absent workbook
checksum); or (c) a separate error with its own prompt?

**A7.4** 🎯 Correct rule:
Absence is a hard block, identical to mismatch.

Why
The metadata sheet is:

Required for template integrity

Required for checksum validation

Required for version tracking

A missing metadata sheet means:

The template is malformed

The checksum cannot be validated

The template cannot be trusted

Therefore
Absent = hard block, with the same dialog as mismatch:

“Template metadata missing — cannot load template.”

No auto-pass, no fallback.

---

**Q7.5** The workbook checksum cell address (in the `ProjectBudgetinator` sheet) is
"determined at implementation time" and must be documented before the Ph1 gate. Who
is responsible for determining this address — is it fixed by the developer when
implementing the checksum feature and then written into the constitution, or is it
defined in `docs/template_packaging_guide.md` only (not in the constitution body)?
Which document is the authoritative cell-address record?

**A7.5** The developer determines the cell address during implementation, but the authoritative record must be placed in the constitution, not only in the packaging guide.

Why
The checksum cell is a governance invariant.

Reviewers must be able to verify it without digging into implementation details.

The packaging guide is procedural; the constitution is normative.

Therefore
Authoritative location:

The constitution (main body or an appendix referenced by the constitution)

Secondary location:

docs/template_packaging_guide.md (for developer workflow)

Flow
Developer chooses the cell (e.g., ProjectBudgetinator!B2).

Developer implements checksum writing/reading.

Developer updates the constitution with the chosen address.

Packaging guide references the same address.

---

## §8.1 — Zero vs Empty

**Q8.1** The in-memory representation stores all numeric values as Python `float`
(e.g., `2.0` for partner number 2). When these values are **written to Excel cells**
via openpyxl, are partner-number and WP-number cells written as `float` (`2.0`) or
coerced to `int` (`2`) before writing? The formatted display string (`P2 ACME`,
`WP3`) is derived on-the-fly, but the raw cell value in the saved `.xlsx` may affect
external tooling that reads the file.

**A8.1** 🎯 Correct rule:
They must be written to Excel as integers.

Why this is the only defensible choice
Partner numbers and WP numbers are semantically integers.

Writing them as 2.0 introduces ambiguity for external tools.

Excel itself will happily store 2 as a numeric cell with no loss of fidelity.

The in‑memory float representation is an internal convenience, not a persistence format.

Therefore
When writing to Excel:

Partner numbers → int

WP numbers → int

All other numeric values → written as floats unless explicitly integer‑typed

This keeps the saved .xlsx clean, predictable, and compatible with external tooling.

---

## §8.2 — Plausibility Checks

**Q8.2** The ±0.01 sum tolerance is "permanently immutable in production." For
templates handling very small financial values (e.g., sub-cent per-unit rates, or
currencies with small denominations), ±0.01 could be a meaningful error margin. Is
the immutability of ±0.01 an unconditional design decision, or is there a future path
to per-template tolerance definition (via `_rules.py`) if a real use case arises?

**A8.2** 🎯 Correct interpretation:
±0.01 is permanently immutable in production.

Why
It is a governance invariant, not a template preference.

Allowing per‑template tolerances would undermine cross‑template comparability.

The constitution explicitly calls it “permanently immutable.”

Future path?
If a real use case emerges (e.g., micro‑denomination currencies), it would require:

A constitutional amendment

A new governance rule

A version bump to the template schema

But as written, there is no override mechanism in _rules.py.

---

**Q8.3** Custom plausibility rules "may be added per template by subclassing
`BaseRule`." Where does `BaseRule` live in the application? In
`src/validation/rules.py`? And when `_rules.py` subclasses `BaseRule`, does the
template's `_rules.py` import `BaseRule` from the application package
(`from src.validation.rules import BaseRule`), or does the application inject
`BaseRule` into the `_rules.py` execution context? Since `_rules.py` is executed in
the application runtime, either approach is possible — which is intended?

**A8.3** 🎯 Correct rule:
BaseRule lives in src/validation/rules.py, and _rules.py imports it normally.

Why this is the intended design
_rules.py is executed as normal Python, not in a sandbox.

The application should not inject names into its execution context — that creates hidden magic.

Explicit imports make template rules auditable and reviewer‑friendly.

Therefore
In _rules.py:

python
from src.validation.rules import BaseRule

class MyCustomRule(BaseRule):
    ...
No injection, no magic globals — explicit, predictable imports only.

---

## §8.3 — Audit Trail

**Q8.4** The `mask_triggered` field in journal cell-edit entries records "all cascade
effects triggered by the mask engine." What is the **data type and structure** of this
field? For example: a JSON array of `{"cell": "Sheet1!B2", "old_value": 0.0,
"new_value": 150.0}` objects, a plain string description, a list of cell references
only, or something else? The constitution defines the other fields' types (numbers,
ISO 8601 strings, etc.) but does not specify `mask_triggered`'s format.

**A8.4** A8.4 — What is the structure of mask_triggered?
🎯 Correct rule:
mask_triggered is a JSON array of structured objects, each describing one cascade effect.

Structure:
json
[
  {
    "cell": "Sheet1!B2",
    "old_value": 0.0,
    "new_value": 150.0
  },
  {
    "cell": "Sheet1!C2",
    "old_value": 10.0,
    "new_value": 12.5
  }
]
Why this structure
It is machine‑readable.

It is consistent with the rest of the audit log schema.

It supports replay, debugging, and forensic analysis.

It avoids lossy string descriptions.

Therefore
mask_triggered = JSON array of {cell, old_value, new_value} objects.

---

**Q8.5** The journal `<YYYYMMDD>` date portion in the filename: is this the calendar
date at the **moment the first session of the day begins** (i.e., the login
timestamp), or the calendar date at the **moment the first journal entry is written**
for that day? In the vast majority of cases these are the same, but when sessions
span midnight, they may differ. Which is used?

**A8.5** 🎯 Correct rule:
Use the calendar date of the first journal entry written that day.

Why
It aligns with the log‑rotation semantics (rotation happens on write).

It avoids ambiguity when sessions span midnight.

It ensures that all entries in a file correspond to the date in the filename.

Therefore
If a session starts at 23:55 but the first edit occurs at 00:03, the filename uses the new date.

---

**Q8.6** "Loading another user's config file is an admin-only action" requiring "admin
role + password re-entry." Does the **`dev` role** have this same capability (load
another user's config with password re-entry), or is it strictly limited to the
`admin` role? The permission set distinguishing admin from dev is deferred to Ph2,
but this specific action's role requirement should be clarified now.

**A8.6** No — only the admin role may load another user’s config.

Why
The constitution explicitly ties this action to “admin role + password re‑entry.”

The dev role is not a superuser; it is a development/testing role.

Cross‑user config access is a security‑sensitive operation.

Therefore
admin → allowed (with password re‑entry)

dev → not allowed

user → not allowed

This distinction must hold even before the full Ph2 permission model is implemented.

---

**Q8.7** The startup heal table entry "Stale instance sentinel found with no active
instances — Remove the stale sentinel file from `/app/runtime/instances/`" appears to
conflate two different sentinel types. The template-update sentinel lives in
`/app/templates/` and the instance registration files live in
`/app/runtime/instances/`. Is the heal table entry referring to a **stale instance
registration file** (in `runtime/instances/`) or to a **stale template-update
sentinel** (in `app/templates/`)? Or both?

**A8.7** 🎯 Correct interpretation:
The heal table entry refers to a stale instance registration file, not the template‑update sentinel.

Why
The path /app/runtime/instances/ contains instance registration files only.

Template‑update sentinels live in /app/templates/.

The heal table is describing startup‑time cleanup of runtime artifacts.

Therefore
The correct reading is:

“If a stale instance registration file exists and no active instances are running, remove it.”

No ambiguity with template‑update sentinels.

---

**Q8.8** `HealEvent` is referenced as the type for `self._post_auth_heal_events:
list[HealEvent]`. Where in the source tree is `HealEvent` defined or intended to be
defined? In `src/core/`, `src/services/`, or somewhere else? Is it a Ph1
deliverable?

**A8.8** 🎯 Correct rule:
HealEvent must be defined in src/core/heal.py (or equivalent), and it is a Ph1 deliverable.

Why
The constitution references HealEvent as a concrete type.

Anything referenced in the constitution must exist by the phase gate.

src/core/ is the correct home for cross‑cutting lifecycle constructs (startup, shutdown, healing).

Therefore
Ph1 must include:

Code
src/core/heal.py
    class HealEvent:
        ...
Even if the class is minimal in Ph1, it must exist.

---

## §9 — User Experience Principles

**Q9.1** The 80% undo stack warning is described as shown "once per session." Does
"session" here mean a **login session** (from login to application quit) or a **file
session** (from file open to file close)? In a single login, a user can open, close,
and re-open multiple files. The undo stack is cleared on file close. Should the
"once per session" warning threshold reset on each file close, or only on application
restart?

**A9.1** Rule:  
“Session” here means a file session, not a login session.

The undo stack is per file and cleared on file close.

The 80% warning is tied to that stack, so its “once per session” scope should reset whenever the file is closed.

Therefore:

Open file → first time hitting ≥80% → show warning.

Close file → undo stack cleared, warning reset.

Reopen same or another file → warning can show again.

No need to restart the whole app to reset it.

---

**Q9.2** The `ENABLE_STALE_LOCK_CHECK` feature flag (which transitions step 5 from
"INTENTIONALLY SKIPPED" to active) — what is the **technical mechanism** of this
flag? Is it: (a) a Python boolean constant in source code; (b) an environment
variable; (c) a key in a config file; or (d) something else? Who sets it and how?

**A9.2** Rule:  
ENABLE_STALE_LOCK_CHECK is an environment variable feature flag.

Type: string/boolean environment variable (e.g., ENABLE_STALE_LOCK_CHECK=1).

Read at startup by the Python app.

If set to a truthy value → step 5 becomes active; otherwise → “INTENTIONALLY SKIPPED”.

Who sets it?

For Ph1: set in docker-compose.yml under environment:.

Not user‑toggled in the UI; it’s an operator/deployment‑time switch.

---

**Q9.3** The greeting screen shows a "Step N of M" progress indicator. M is defined
as the greeting screen's own step count ("3–4 steps depending on Welcome vs Welcome
Back variant"). Neither the Welcome flow nor the Welcome Back flow steps are defined
anywhere in the constitution. Must the steps of these flows be specified before the
Ph1 gate? Or is the greeting screen step count purely an implementation-time decision?

**A9.3** Rule:  
Yes—the steps must be specified before the Ph1 gate.

Because:

The UI shows “Step N of M”.

M is defined as “3–4 steps depending on variant”.

Without a defined step list, reviewers cannot verify correctness.

Therefore:

The concrete step sequences for Welcome and Welcome Back must be documented (even briefly) in the constitution or a referenced UX appendix before Ph1 closes.



---

**Q9.4** The application provides light and dark themes during alpha and beta phases.
Do these themes carry through into the rc and stable/production phases, or does the
application revert to a single fixed theme at rc? (The constitution defers "full
colour/font customisation" to post-beta but does not explicitly confirm light/dark
toggle survives the rc gate.)

**A9.4** Yes—light/dark theme toggle persists into rc and stable.

Alpha/beta are where the themes are introduced and iterated.

“Full colour/font customisation” is deferred, but not the basic light/dark choice.

Removing the toggle at rc would be a regression in user control and accessibility.

So:

Light/dark remains a supported, user‑visible preference in rc and production.

Later phases may add more granular theming, but they don’t remove this baseline.

---

**Q9.5** `Preferences → System → Cleanup` enables "selective deletion of archived log
and journal files." Does this cleanup scope include *only* files in
`logs/system/archive/` and `logs/user_actions/archive/`, or does it also cover:
comparison logs in `logs/comparisons/`, snapshots in `logs/comparisons/snapshots/`,
and rejected-files reports in `logs/rejected_files_reports/`? Is the cleanup scope
intentionally limited to archived files only?

**A9.5** Rule:  
Cleanup is intentionally limited to archived files only:

logs/system/archive/

logs/user_actions/archive/

It does not cover:

logs/comparisons/

logs/comparisons/snapshots/

logs/rejected_files_reports/

Those are operational artifacts, not “archived history” in the same sense.

Therefore:

Preferences → System → Cleanup = selective deletion of archived system and user‑action logs only.

Anything outside those archive directories is out of scope unless explicitly added by a future amendment.


---

## §9.1 — Application Menu Structure

**Q9.6** "Create from Scratch" produces a file that "will fail template validation"
on the normal File → Open flow. Is there any user-facing warning, tooltip, or dialog
copy at the point of creation informing the user that the resulting file cannot be
re-opened within the application? Or is the user expected to discover this implicitly?

**A9.6** 🎯 Correct rule:
Yes — the user must be explicitly warned at creation time.

“Create from Scratch” produces a workbook that fails template validation and therefore cannot be re‑opened through the normal File → Open flow. That is too severe a consequence to leave implicit.

Therefore
At the moment of creation, the UI must show:

A modal warning

With explicit language such as:
“Files created from scratch cannot be re‑opened in the application unless manually brought into compliance with a template.”

The user must confirm before the file is created.

Why this is required
Prevents accidental creation of unusable files

Aligns with the constitution’s UX principle of “no surprises”
Ensures the user understands the one‑way nature of this action
---

**Q9.7** "Create from Template" step 2 allows the user to select either a template
file or "an already-created validated file." Templates live in `/app/templates/` and
validated workbooks in `/app/workbooks/`. Is the file picker in step 2 a
**multi-location picker** that can browse both directories, or does it only browse one
location (and if so, which)? How does the picker distinguish the two cases if both
`.xlsx` files are shown?

**A9.7** 🎯 Correct rule:
Step 2 uses a multi‑location picker that can browse both:

/app/templates/ (template files)

/app/workbooks/ (validated workbooks)

How the picker distinguishes them
Both are .xlsx files, so the picker must classify them by directory, not extension.

Files from /app/templates/ → treated as templates

Files from /app/workbooks/ → treated as validated workbooks

Why this is necessary
The user must be able to choose either source

The app must know which validation path to apply

A single unified picker avoids confusing UX divergence

---

## §9.2 — User Preferences

**Q9.8** When a config file is renamed to `active_config_till_YYYY-MM-DD` (during a
Load Config from File operation), the `active_config` key inside that renamed file
would still point to the old filename. After the rename, is the `active_config` key
inside the renamed file **updated to the new filename** (so the file remains self-
consistent), **cleared**, or **left unchanged** (making it stale/incorrect in the
renamed file)?

**A9.8** 🎯 Correct rule:
The active_config key must be updated inside the renamed file.

Why
The renamed file becomes a historical artifact

It must remain self‑consistent

Leaving the old filename inside the file creates a broken reference

Clearing it would destroy provenance

Therefore
After renaming:

Code
active_config: "active_config_till_YYYY-MM-DD"
This preserves internal consistency and auditability.

---

**Q9.9** The `default_save_path` preference is blank until set and applies to "Save"
and "Save As" operations (new install default: `/app/workbooks/`). Is
`default_save_path` used as the *initial directory seed* for the **Save As** dialog
on every invocation (not just new installs), or does the Save As dialog always seed
from the last-used *save* path (similar to how Open seeds from last-used open path),
with `default_save_path` only as the fallback when no last-used save path exists?

**A9.9** 🎯 Correct rule:
default_save_path is the fallback seed, not the primary seed.

Behavior:
If a last-used save path exists:  
Save As dialog seeds from last-used save path.

If no last-used save path exists:  
Save As dialog seeds from default_save_path.

If default_save_path is blank:  
Seed from /app/workbooks/.

Why
This mirrors the Open dialog’s “last-used path” behavior

It respects user workflow patterns

It keeps default_save_path as a preference, not a forced override

---

**Q9.10** When an admin loads another user's `user_<username>.config.json` via "Load
Config from File," that file becomes the admin's *active config*. The admin will now
operate the application with another user's preferences (theme, highlight depth, undo
depth, etc.) for as long as they remain on that config. Is this the intended
behaviour, or should "Load Config from File" be a **read-only review operation** for
admins (viewing without adopting)?

**A9.10** 🎯 Correct rule:
Admins must adopt the loaded config — not view it read‑only.

Why
The constitution explicitly states:
“Loading another user’s config file is an admin-only action requiring admin role + password re-entry.”

This implies full activation, not inspection.

The app has no concept of a “read‑only config viewer.”

Admins often need to reproduce user environments exactly to debug issues.

Therefore
When an admin loads user_<username>.config.json:

It becomes the admin’s active config

All preferences (theme, highlight depth, undo depth, etc.) apply immediately

The admin remains in that config until they switch back

This is intentional and correct.

---

## §9.3 — File Operation Dialog Flows

**Q9.11** The Compare picker has two modes: (A) multi-select and (B) sequential
add-files. In mode (A) multi-select, does the Qt/PyQt6 `QFileDialog` in multi-select
mode provide a reliable, ordered selection list? If the OS or Qt layer does not
preserve the user's click order, does the lexicographic fallback apply for (A) always,
or only when click-order cannot be detected?

**A9.11** 🎯 Correct rule:
Qt/PyQt6 does not guarantee click‑order preservation in multi‑select mode.

Some platforms return selections in click order

Others return them in filesystem order

Others return them in arbitrary internal order

Because of this inconsistency, the constitution’s lexicographic fallback must apply always for mode (A), not conditionally.

Therefore
Mode (A) multi‑select always uses lexicographic ordering, regardless of whether Qt happens to preserve click order on a given platform.

Why this is the only safe rule
Ensures deterministic comparison ordering

Avoids platform‑dependent behavior

Keeps Compare output reproducible and reviewer‑proof

---

**Q9.12** The Compare output JSON specifies "at minimum: a list of field values that
differ between files, the partner count per file, and the work package count per
file." Are any of the following fields **also required** (not merely optional):
comparison timestamp, file paths/names of compared files, template ID used for
validation, application version at time of comparison? Or is the "at minimum" list
the exhaustive required set?

**A9.12** 🎯 Correct rule:
The “at minimum” list is exhaustive for required fields.

Required:

list of differing field values

partner count per file

work package count per file

Optional (but recommended):

comparison timestamp

file paths/names

template ID

application version

user ID

instance ordinal

Why
The constitution intentionally defines a minimal required schema so that:

Compare remains lightweight in Ph1

Future phases can extend the schema without breaking compatibility

No reviewer can block Ph1 on metadata that was never mandated

So: only the three listed fields are required.

---

**Q9.13** In the Add Work Package dialog, step 2 handles the case where the entered
value is *lower* (Delete WP path) or *equal* (no-op, silent close). Where precisely
does the hard-block validation for a value of **0 or below** appear in the step
sequence? Is it checked at step 2 before any comparison to the current WP count, or
is it checked at the point the user clicks Commit?

**A9.13** 🎯 Correct rule:
The hard‑block validation for 0 or below occurs immediately at step 2, before any comparison to the current WP count.

Why this ordering is correct
Values ≤ 0 are invalid input, not a semantic choice

Invalid input must be rejected before any business logic (delete/no‑op/add) is evaluated

Prevents misleading UX (e.g., showing delete‑WP logic for “0”)

Therefore
Step 2 logic is:

User enters a number

If ≤ 0 → immediate hard‑block error

Else if `< current max WP → Delete WP path**

Else if `== current max WP → no‑op, close dialog**

Else → Add WP path

This keeps the dialog predictable and prevents invalid values from flowing into later logic.

---

## §10 — Security

**Q10.1** The registered email as second authentication factor is described as
"something you know" (entering the correct address proves identity). This makes the
authentication scheme "two things you know" (password + email), rather than classical
MFA ("something you know" + "something you have or are"). Is the project accepting
this as its security posture for the foreseeable future, or is a genuine second-factor
(TOTP/HOTP token, hardware key) planned before any external release? This affects
how security reviewers classify the authentication strength.

**A10.1** Rule:  
Yes, the project is explicitly accepting “two things you know” (password + email) as its security posture for the foreseeable future.

The email-as-second-factor is not a true second factor in the MFA sense.

It is closer to a strengthened single-factor scheme.

A genuine second factor (TOTP/HOTP, hardware key, etc.) is not required before external release under the current constitution; introducing it would require a future governance amendment and UX changes. Security reviewers should classify the current scheme accordingly.

---

**Q10.2** The canonical startup sequence is: Startup Heal → Startup Checklist →
Greeting Screen → Heal Recovery Summary → Main Window. MFA collection "runs in
sequence with (before or after) the startup checklist — it is not embedded as part
of checklist step 6." If MFA runs *before* the checklist, it occurs before any
startup checks have passed — including the template integrity check. Is it acceptable
for a user to begin authentication before template integrity is confirmed? If MFA runs
*after* the checklist, at which numbered position does it appear in the canonical
sequence?

**A10.2** Rule:  
MFA must run after the Startup Checklist, not before.

It is not acceptable to begin authentication before template integrity and other startup checks have passed.

The user should only be asked to authenticate into a known-good environment.

Canonical sequence becomes:

Startup Heal

Startup Checklist

MFA collection

Greeting Screen

Heal Recovery Summary

Main Window

So: MFA is a distinct step between the checklist and the greeting screen.

---

**Q10.3** The login attempt counter is decremented (attempt consumed) on "any failed
submission." Does submitting the login form with **one or both fields left blank**
constitute a "failed submission" that consumes an attempt, or is blank-field
submission rejected client-side (before the attempt counter is touched)?

**A10.3** Rule:  
No. Submitting the login form with one or both fields blank must not consume an attempt.

Blank username or password is a client-side validation error.

The attempt counter is only decremented for syntactically valid submissions that fail authentication (wrong password, wrong email, etc.).

So:

Blank fields → inline error, no counter change.

Non-blank but incorrect → attempt consumed.

---

**Q10.4** `mfa_cooldown_failures` resets "on successful login or when
`now >= mfa_cooldown_expiry`." The cooldown expiry is only set after 5 consecutive
failures. For the reset triggered by `now >= mfa_cooldown_expiry`: does the reset
happen **proactively** (a background check writes `mfa_cooldown_failures = 0` to
`accounts.json` as soon as the clock passes the expiry), or **lazily** (the reset
occurs only at the moment of the next login attempt when the condition is evaluated)?
If lazy, `mfa_cooldown_failures` may remain non-zero in `accounts.json` even after
the cooldown has technically expired.

**A10.4** Rule:  
The reset is lazy, not proactive.

mfa_cooldown_failures is reset when the next login attempt is evaluated, if now >= mfa_cooldown_expiry.

There is no background job that writes a reset at the exact expiry time.

Implication:

accounts.json may show a non-zero mfa_cooldown_failures even after the cooldown has technically expired.

On the next attempt, the app checks the timestamp, sees that the cooldown has passed, resets the counter in memory, and persists the reset as part of that flow.

---

## §11 — Versioning

**Q11.1** `validated_with_template_id` is "updated in-memory at validation time;
written to disk only at the next save. No disk write occurs solely for this field
update during file open." If the user opens a file against a newer template (which
triggers an in-memory update to `validated_with_template_id`), then closes the file
**without saving**, the updated field is lost. On the *next* open of the same file,
will the validation repeat and the field update again? Is there any user-visible
indication that the template validation succeeded but was not yet persisted?

**A11.1** 🎯 Correct rule:
If the user closes without saving, the updated validated_with_template_id is lost, and on the next open:

Validation runs again,

The field is updated again in memory,

And again not persisted unless the user saves.

Is there a user-visible indication?
No.  
There is intentionally no banner, toast, or dialog informing the user that:

Validation succeeded, but

The updated template ID has not yet been written to disk.

Why this is correct
The field is metadata, not user data.

The constitution explicitly forbids writing to disk solely for this update.

The user should not be burdened with internal versioning mechanics.

So: validation repeats until the user saves, and this is silent by design.

---

**Q11.2** The `ProjectBudgetinator` sheet contains a `template_checksum` field. This
is separate from the workbook checksum. What does `template_checksum` represent
exactly — is it: (a) the checksum of the template as it was when the workbook was
*created*; (b) the checksum of the template as it was when the workbook was *last
validated*; or (c) a live copy of the current template's checksum from
`_TemplateMetadata!A1`? Can this field mismatch the currently installed template's
checksum during normal use, and if so, is that mismatch meaningful?

**A11.2** 🎯 Correct rule:
template_checksum represents the checksum of the template at the time the workbook was last validated.

That is option (b).

Why this is the only workable interpretation
Option (a) “checksum at creation” becomes meaningless after template updates.

Option (c) “live copy of current template checksum” would require writing on every open, which the constitution forbids.

Validation is the moment when the workbook is known to be structurally consistent with a template — that is the correct time to record the checksum.

Can it mismatch the currently installed template?
Yes — and that mismatch is meaningful.

A mismatch indicates:

The workbook was validated under an older template,

The installed template has since changed,

The workbook has not yet been revalidated under the new template.

This is expected and intentional.

---

**Q11.3** `__schema__` (the workbook structure version) "increments whenever the
workbook schema changes." What defines a "workbook schema change" — is it:
(a) any change to the `ProjectBudgetinator` sheet field list; (b) any change to the
template column structure; (c) any change to `partner_wp_schema.json`; or (d) a
developer-defined increment in `src/version.py`? Who triggers the increment and when
is it done?

**A11.3** 🎯 Correct rule:
A “workbook schema change” is any change to the structure of the workbook that affects the data model, including:

Changes to the ProjectBudgetinator sheet field list (a)

Changes to the template column structure (b)

Changes to partner_wp_schema.json that affect workbook layout (c)

Who increments it?
The developer, by manually bumping the schema version in src/version.py.

When?
Whenever a change is introduced that would make:

A workbook created under the old schema incompatible with the new schema, or

A workbook created under the new schema incompatible with older versions of the app.

Why this is correct
Schema versioning is a governance artifact, not an emergent property.

It must be explicitly controlled, not inferred.

---

**Q11.4** When the `ProjectBudgetinator` sheet is auto-created at file open, the
`app_version` field is set to `"UNKNOWN"` with the explanation that
"auto-populating with real values is avoided because doing so would imply provenance
the system cannot guarantee." But the current application version is always *known*
at the time of auto-creation (it is in `src/version.py`). Why would `app_version`
be `"UNKNOWN"` at auto-creation time rather than the current running version? Is the
intent that `app_version` records the version under which the workbook was
*originally authored* (unknown for legacy files) rather than the version that created
the sheet?

**A11.4**🎯 Correct rule:
app_version records the version under which the workbook was originally authored, not the version that created the sheet.

Why "UNKNOWN" is correct
When auto-creating the ProjectBudgetinator sheet:

The workbook is legacy — it predates the sheet.

The system cannot know which version originally authored the workbook.

Writing the current version would falsely imply provenance.

Therefore:

Auto-created sheet → app_version = "UNKNOWN"

Newly created workbook → app_version = current version

This preserves historical truth.

---

**Q11.5** The `ProjectBudgetinator` sheet transitions from `xlSheetHidden` (alpha–beta)
to `xlSheetVeryHidden` (rc and production). Is this transition: (a) driven
automatically by code that checks the current application version; (b) applied
manually by the developer when creating the rc build/template; or (c) triggered by a
one-time migration step at the Ph3 gate? How does the transition apply to *existing*
workbooks that already have `xlSheetHidden` sheets when the application upgrades to rc?

**A11.5** 🎯 Correct rule:
The transition is automatic, driven by application version, not manual edits or one-time migrations.

Mechanism
The application checks its own version at runtime.

If running in rc or production mode, it sets the sheet state to xlSheetVeryHidden when saving or creating workbooks.

Alpha/beta builds use xlSheetHidden.

What about existing workbooks?
When an existing workbook is opened under an rc or production build:

The sheet remains in whatever state it was saved in (likely xlSheetHidden).

On the next save, the application upgrades it to xlSheetVeryHidden.

Why this is correct
Avoids destructive migrations.

Ensures consistency going forward.

Keeps the sheet state aligned with the build channel.

---

## §12 — Phase Definitions

**Q12.1** Ph1 scope includes "full startup integrity checks (§9)." Startup check
step 5 is explicitly described as "INTENTIONALLY SKIPPED" during Ph1 (and until just
before Beta). Does the Ph1 gate criterion "full startup integrity checks" require all
8 checklist steps to be implemented and passing, or is it satisfied when all scheduled
steps are present and step 5 is formally marked "INTENTIONALLY SKIPPED" with the
feature-flag mechanism in place?

**A12.1** 🎯 Correct rule:
Ph1 is satisfied when all scheduled steps are implemented AND step 5 is formally marked “INTENTIONALLY SKIPPED” with the feature‑flag mechanism in place.

Meaning:

Steps 1–4 and 6–8 must be implemented and passing.

Step 5 must exist, but must be explicitly disabled via the ENABLE_STALE_LOCK_CHECK flag.

The presence of the step + the skip logic is the Ph1 deliverable.

Why
The constitution explicitly states step 5 is intentionally skipped until just before Beta.

Ph1’s gate criterion is “full startup integrity checks,” which means “all checks that are scheduled for Ph1,” not “all checks that will ever exist.”

So: Ph1 passes with step 5 present but inactive.

---

**Q12.2** Ph2 scope includes "schema-strict file rejection (non-matching)." §2.2b
defines this rejection as part of the file-open flow and seems to be a Ph1 component
(the file picker and validation are described in §2.2a/b as core Ph1 features). Is
"schema-strict rejection" as a Ph2 item referring to: (a) a *new, stricter* validation
step added in Ph2; (b) *activating* a Ph1 stub that currently passes all files; or
(c) something else entirely?

**A12.2** 🎯 Correct interpretation:
It refers to activating a stricter validation path that already exists conceptually in Ph1 but is not fully enforced.

So the answer is (b).

Why
§2.2a/b define the matching/non‑matching file‑open flow as core Ph1 behavior.

But Ph1 does not enforce full schema‑strict rejection — it performs structural validation but does not block all mismatches.

Ph2 introduces the strict version:

full schema enforcement

no fallback

no “best effort” opens

hard blocks on any mismatch

So: Ph1 = validation exists; Ph2 = strict enforcement becomes mandatory.

---

**Q12.3** The Ph3 scope includes "audit trail viewer." Is the audit trail viewer
intended to be: (a) a read-only in-app panel that displays journal JSON entries
(possibly with search/filter); (b) a separate window/dialog accessible from a menu;
or (c) something integrated into the Diagnostics dashboard? What is the minimum
definition of this feature for the Ph3 gate?

**A12.3** 🎯 Correct rule:
The audit trail viewer must be a read‑only in‑app panel that displays journal entries with basic filtering.

So the answer is (a).

Minimum Ph3 deliverable:
An in‑app viewer (panel or dialog)

Read‑only

Displays parsed JSON journal entries

Supports at least:

date filter

event‑type filter

simple search (text match)

What it does not need in Ph3:
Editing

Export

Multi‑file aggregation

Visualizations

Integration into Diagnostics (that’s optional)

A separate window vs. panel is an implementation detail — the governance requirement is read‑only visibility into journal JSON.

---

**Q12.4** Ph2 introduces MySQL "for workbook metadata and audit persistence; every
file open/save/close operation is recorded as a database entry." §8.3 already defines
a JSON-file-based audit trail for cell-level changes. The OPEN_ITEMS section notes the
JSON→MySQL transition strategy is undefined. For Ph2 planning purposes: do the JSON
journal files (`user_journal_<YYYYMMDD>_<username>.json`) **continue to exist** in
Ph2 alongside MySQL, or does MySQL fully replace them for *all* audit events
(including cell-level changes)?

**A12.4** 🎯 Correct rule:
Yes — JSON journal files continue to exist in Ph2.

MySQL does not replace them in Ph2.

Why
§8.3 defines JSON journals as the authoritative cell‑level audit trail.

The JSON→MySQL transition strategy is explicitly an OPEN_ITEM.

Ph2 introduces MySQL for file‑level metadata (open/save/close), not cell‑level events.

Therefore
In Ph2:

File‑level events → recorded in MySQL

Cell‑level events → still written to JSON journals

Both systems coexist

Full replacement would require a future constitutional amendment.

---

**Q12.5** The Ph4 gate criterion includes "final release tag" as both a criterion and
the output of meeting the criteria. As written, the gate "requires" a tag that cannot
exist until after the gate passes. Should the Ph4 gate criterion read: "all preceding
criteria met; final release tag applied after criteria are confirmed"? Please confirm
the intended ordering.

**A12.5** 🎯 Correct rule:
The gate criterion should read:

“All preceding criteria met; final release tag applied after criteria are confirmed.”

Why
A tag cannot exist before the gate passes.

The tag is the output of passing the gate, not a prerequisite.

This matches standard release engineering practice.

Therefore
The intended ordering is:

Meet all Ph4 criteria

Reviewer confirms

Apply final release tag

Gate is officially closed

---

## §14 — Dependencies Management

**Q14.1** The `requirements-dev.txt` (development tool pins) is referenced as an
existing file, while `requirements-build.txt` is explicitly flagged as "does not yet
exist and is a Ph1 deliverable." Does `requirements-dev.txt` **already exist** in the
repository, or is it also a Ph1 deliverable (just one not yet flagged as missing)?

**A14.1** 🎯 Correct rule:
requirements-dev.txt already exists and is not a Ph1 deliverable.

Why
The constitution explicitly flags only requirements-build.txt as missing and required for Ph1.

requirements-dev.txt is referenced as an existing artifact, not a future deliverable.

It contains development‑only tooling pins (linters, formatters, type checkers, etc.) and is already part of the workflow.

Therefore
requirements-dev.txt → exists today

requirements-build.txt → must be created for Ph1

---

**Q14.2** §14.3 states "CVE scanning runs before any out-of-house Beta test" and
mentions "manual checks via PyPI Safety or equivalent are sufficient during
development phases." But §10 (updated in R2) names only "Trivy, Grype, or Snyk CLI"
as approved CVE scanners. Is **PyPI Safety** an approved scanner in addition to the
three named tools, or has it been superseded? Please clarify the complete approved
scanner list.

**A14.2** 🎯 Correct rule:
No — PyPI Safety is no longer an approved scanner.

The authoritative list is the one in §10 (R2 update):

Trivy

Grype

Snyk CLI

These are the only approved tools for CVE scanning.

Why
§10 supersedes §14.3 because it is the more recent revision.

PyPI Safety is useful for quick checks but does not meet the project’s supply‑chain rigor requirements.

The constitution’s security posture requires scanners that cover OS packages, Python dependencies, and container layers — Safety does not.

Therefore
Approved scanners = Trivy, Grype, Snyk CLI.  
Safety is optional for developer convenience but not an approved gate tool.

---

**Q14.3** The license-audit script is described as "a Ph2 deliverable" that "must run
at each phase gate." If the script does not exist until Ph2, it cannot run at the
Ph1 gate. Does "each phase gate" mean: (a) every gate **from Ph2 onwards**
(Ph1 gate is exempt pre-script); or (b) the script is retroactively applied at the
Ph2 gate covering Ph1 work as well? Please confirm the intended scope.

**A14.3** 🎯 Correct rule:
“Each phase gate” means each gate from Ph2 onward.

Why
The script is a Ph2 deliverable.

It cannot run at the Ph1 gate because it does not exist yet.

The constitution does not require retroactive application of tooling that did not exist at the time.

Therefore
Ph1 gate → exempt

Ph2 gate → script must run

Ph3 gate → script must run

Ph4 gate → script must run

No retroactive enforcement.

---

## Cross-Cutting Issues

**QX.1** `docs/OPEN_ITEMS.md` is referenced throughout the constitution as the
tracking location for deferred items. When was (or when must) this file be created?
Is it a **Ph0 gate deliverable** (must exist before Ph0 is formally complete), or has
it been created already? Similarly, `docs/deviations.md` is referenced in §13 — when
must this file be created and by which gate?

**AX.1** 🎯 Correct rule:
Both files must exist by the Ph0 gate.

Why
OPEN_ITEMS.md is referenced throughout the constitution as the canonical backlog of deferred work.

A phase cannot close if its deferred items have nowhere to be recorded.

deviations.md is part of the deviation protocol (§13), which applies from the moment development begins.

Therefore
Ph0 gate requires both files to exist, even if initially empty.

They are foundational governance artifacts, not future deliverables.

---

**QX.2** `config/deprecation_policy.json` is used by startup heal to identify
deprecated config keys, minimum supported versions, and replacement mappings. Is this
file a **Ph0 deliverable**, a **Ph1 deliverable**, or is it already present in the
repository? If it does not exist yet, startup heal cannot perform the full deprecation
check it is supposed to perform.

**AX.2** 🎯 Correct rule:
deprecation_policy.json is a Ph1 deliverable.

Why
Startup heal is a Ph1 feature.

Deprecation checks are part of startup heal.

Without this file, startup heal cannot perform its full responsibilities.

Therefore
It does not need to exist at Ph0.

It must exist by the Ph1 gate.

---

**QX.3** `src/config/config_reader.py` and `src/config/config_writer.py` are Ph1
deliverables in `src/config/`. `accounts.json` is a config file in `/app/config/`.
Should `accounts.json` be **read and written exclusively through `config_reader.py`
and `config_writer.py`** (the governed config layer), or is `accounts.json` treated
as a special-case file read directly by the auth module (`src/auth/__init__.py`)
without going through the config abstraction layer?

**AX.3** 🎯 Correct rule:
Yes — accounts.json must be read and written exclusively through config_reader.py and config_writer.py.

Why
The config layer exists to enforce governance, validation, and consistency.

Allowing the auth module to bypass it would create a privileged, ungoverned code path.

accounts.json is a config file in /app/config/, not a special case.

Therefore
Auth module → calls config_reader/config_writer

No direct file I/O in src/auth/

This keeps all config persistence under a single governed abstraction.

---

**QX.4** The `logs/system/YYYY-MM-DD-system.log` file uses `system` both as the
directory name (`logs/system/`) and as the username token in the filename. The
resulting path is `logs/system/YYYY-MM-DD-system.log`. Is this doubling of `system`
intentional, or should the pre-auth log use a different token (e.g., `_preauth`) to
avoid the redundancy?

**AX.4** 🎯 Correct rule:
Yes — the doubling is intentional.

Why
Directory name (logs/system/) identifies the log category.

Filename token (system) identifies the user (pre‑auth system user).

Other logs follow the same pattern:

logs/user_actions/YYYY-MM-DD-<username>.log

logs/comparisons/YYYY-MM-DD-<username>.log

The redundancy is structural, not accidental.

Therefore
No rename is required; the pattern is correct.

---

**QX.5** The `Preferences → Administration → User Management` panel is described as
"not yet implemented" and "grayed out for non-admin users." Is this panel a **Ph1
deliverable** (present but grayed out / partially implemented for admin), a **Ph2
deliverable** (its full implementation is tied to the Ph2 permission model), or is it
acceptable as a fully absent UI element through Ph1?

**AX.5** 🎯 Correct rule:
The panel must exist in Ph1, but grayed out and non‑functional.

Why
The constitution describes it as “grayed out for non‑admin users,” which implies it exists.

Ph1 does not include the permission model or user‑management backend.

But the UI surface must be present to avoid a jarring appearance/disappearance across phases.

Therefore
Ph1: panel present, disabled

Ph2: panel becomes functional

Ph3+: extended features may appear

---

**QX.6** The deviation protocol (§13) states that security deviations "block the gate
until resolved" and require "immediate resolution before any further work proceeds."
If a security deviation is discovered in an *already-merged* commit on `master` after
a gate tag is applied, does "no further work proceeds" mean: (a) a hotfix branch for
the security issue must be created and merged to `master` before the next feature
branch can be opened; (b) all feature development on `develop` stops but emergency
hotfix merges to `master` are permitted; or (c) something else? Please define the
mechanics of "immediate resolution" for post-gate security deviations.

**AX.6** 🎯 Correct rule:
Security deviations discovered after a gate require:

(b) All feature development on develop stops, but emergency hotfix merges to master are permitted.
Why
Security deviations block forward progress, not emergency fixes.

The priority is to restore a secure state on master as quickly as possible.

Freezing develop prevents new work from compounding the issue.

Hotfixes to master are allowed because they resolve the deviation.

Therefore
Mechanics:

A security deviation is discovered on master.

All feature branches pause; no merges into develop.

A hotfix branch is created from master.

The fix is implemented and merged back into master.

develop is rebased or merged forward from the fixed master.
Feature development resumes.

This is the only workflow that preserves both security and development continuity.

---

*End of CONSTITUTION_CLARIFICATION_R3 — 59 questions, awaiting project author responses.*
