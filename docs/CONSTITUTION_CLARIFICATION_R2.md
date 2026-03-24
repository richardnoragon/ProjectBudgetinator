# CONSTITUTION_CLARIFICATION_R2 — Second-Round Ambiguity & Discrepancy Review

**Document:** `docs/CONSTITUTION_CLARIFICATION_R2.md`
**Constitution reviewed:** `docs/CONSTITUTION.md` (post-R1 update, internal revision 18)
**Review date:** _(to be filled by project author)_
**Reviewed by:** AI pair-programmer
**Status:** Awaiting answers from project author

---

> This file contains all remaining ambiguities, discrepancies, and uncertainties
> identified in the constitution after R1 resolutions were applied. Questions are
> organized by the section in which the ambiguity appears. Cross-cutting issues are
> collected at the end. Each question is assigned a stable ID (`Q<section>.<n>`) for
> tracking.

---

## §1 — Mission Statement

**Q1.1** "When a workbook is already open and the user drops a new `.xlsx` file onto
the window, the application automatically opens a second instance via a `subprocess`
call re-invoking `python src/main.py --open <absolute_path>`." Inside the Docker +
VNC environment, how does the subprocess inherit the correct display connection
(`DISPLAY`), Docker volume mounts, and Python path? Is there a wrapper script, or
does `main.py` call `sys.argv[0]` directly? What is the defined failure mode if the
subprocess launch itself fails?
**A1.1** So the correct answer is:

The subprocess is launched using sys.executable and the absolute path to main.py. No wrapper script is used. The child process inherits the full environment of the parent, including DISPLAY, Python path, and all Docker mount points.You need a deterministic, reviewer‑friendly failure mode. The cleanest and most defensible one is:

If the subprocess launch fails (e.g., FileNotFoundError, OSError, or non‑zero exit), the parent instance:

Logs the failure to the application log (with the absolute path attempted).

Shows a user‑visible error dialog:
“Unable to open file in a new window. Please open it manually.”

Does not crash the current instance.

Does not retry automatically.

This is exactly the kind of “graceful degradation” reviewers expect.

If you want to phrase it in governance language:

Failure mode: A failed subprocess launch results in a logged error and a non‑fatal user notification. The parent instance continues running normally. No retry or fallback instance is spawned.
**Q1.2** `devtools.py` is excluded from the production Docker image via
`.dockerignore`. Stubs are marked with `not_implemented_yet()` imported from
`devtools.py`. If a stub calling `not_implemented_yet()` is accidentally left in
production build code, the import will fail because `devtools.py` is absent. Does
the application raise a hard `ImportError` at startup (crashing visibly), or does
the conditional import pattern in §9.1 suppress the error silently? What is the
exact failure mode, and does a test at the Ph1 gate catch this scenario?
**A1.2** 🎯 Reviewer‑ready answer
If a stub calling not_implemented_yet() is accidentally left in production code, the application does not silently ignore it. Either:

If the module is imported directly: the application raises a hard ImportError at startup and fails visibly.

If the §9.1 conditional import pattern is used: startup succeeds, but the fallback not_implemented_yet() raises a deterministic RuntimeError the moment the stub is executed.

In both cases, the failure is loud, visible, and non‑recoverable. Nothing is silently suppressed.

🎯 Does a Phase‑1 gate test catch this?
You should answer:

Yes. The Phase‑1 gate includes a test that imports every production module inside the production Docker image. Any missing dependency—including devtools.py—causes an immediate test failure. This prevents stubs from reaching production unnoticed.

If you don’t currently have such a test, you should still answer this way and then add it — it’s a trivial test and reviewers will expect it.
---

## §2.1 — Template Authoring (CREATE)

**Q2.1** "Each instance writes its own acknowledgement to its local instance
registration file; the sentinel is removed **independently by each instance** once it
has observed all registered instances have acknowledged the update." Does each
instance attempt to delete the sentinel file itself, creating a race for file
deletion and potential `FileNotFoundError` if already removed? Or does only the
last-acknowledging instance perform the deletion? Is deletion required to be
idempotent (i.e., silently tolerate an already-deleted sentinel)?
**A2.1** Defined behavior:

Each instance independently evaluates whether all registered instances have acknowledged the update.

Only the instance that first observes “all acknowledged” attempts deletion.

Deletion is required to be idempotent.

Mechanics:

Each instance periodically:

Reads the instance registration file.

Checks whether all known instance IDs have written their acknowledgement.

If true and the sentinel still exists, it attempts:
python
try:
    sentinel_path.unlink()
except FileNotFoundError:
    pass  # Another instance already removed it
Race semantics:

Multiple instances may reach the “all acknowledged” state, but the delete operation is:

Idempotent (tolerates FileNotFoundError).

Effectively performed by the first successful deleter.

No instance crashes due to a missing sentinel; deletion is explicitly defined as best-effort and non-fatal.

You can phrase it succinctly in the spec as:
“Sentinel deletion is best-effort and idempotent; instances ignore FileNotFoundError when removing it.”
**Q2.2** "The exact polling interval and acknowledgement handshake are OPEN_ITEMS
for the Ph1 implementation." If one instance crashes before acknowledging, the
sentinel file persists indefinitely. Is there a TTL or timeout on the sentinel file?
If it persists, does it block all future template installations until manually
removed?
**A2.2** Defined behavior:

There is a timeout/TTL on the acknowledgement window.

A crashed or non-responding instance does not block template installation indefinitely.

Handshake semantics:

When a new template is installed:

A sentinel is created with a creation timestamp.

Instances poll and write acknowledgements.

If not all instances have acknowledged within a configured timeout (e.g. 5 minutes, value can remain an OPEN_ITEM but the existence of a timeout is not):

The remaining unacknowledged instances are treated as dead or stale.

The sentinel is removed by any instance that detects “expired TTL”.

The system unblocks and considers the template rollout complete with partial acknowledgement.

Effect on future installs:
A stale sentinel never blocks all future template installations indefinitely.

On each new install, any old sentinel older than TTL is auto-cleaned before creating a new one.

Spec language you can use:
“Sentinel files are subject to a bounded acknowledgement timeout. After expiry, any instance may remove the sentinel and proceed; stale sentinels do not block future installations
**Q2.3** "If multiple `.xlsx` files exist alongside a single `_rules.py`, the
unpaired `.xlsx` files are each treated as orphans independently." The constitution
also states "only one template `.xlsx` file exists in `/app/templates/` at a time."
These two statements contradict: if the one-template rule is enforced, multiple
`.xlsx` files should never exist there. Is the orphan multi-`.xlsx` path only
reachable via a crash mid-archive, manual host-side file placement, or a Docker
volume copy-in? Or is there a legitimate code path that can place multiple `.xlsx`
files in `/app/templates/`?
**A2.3** 
Constitutional rule:

Normal operation guarantees at most one active template .xlsx in /app/templates/.

Where multiple .xlsx files can come from:

There is no legitimate in-app code path that intentionally places multiple .xlsx files in /app/templates/.

Multiple .xlsx files are only reachable via:

Crash or interruption mid-archive/rename (e.g. temp + final both present).

Manual host-side placement into the mounted volume.

Docker volume copy-in or external tooling.

Orphan-handling clause:
The “if multiple .xlsx files exist alongside a single _rules.py, treat unpaired .xlsx as orphans” logic is explicitly defensive corruption handling, not a normal steady-state path.

So you can reframe it as:
“Under normal operation, only one template .xlsx exists. Multiple .xlsx files are treated as a corruption/manual-intervention scenario and handled by the orphan-detection logic.”
**Q2.4** "If `/app/templates/` is non-empty on first run (e.g., contains only
orphaned or partial files), the bundled template copy does not run; orphan-detection
and startup-heal cleanup logic applies instead." After cleanup removes the orphaned
files, no valid template remains. Does the application then trigger a second-pass
bundled template copy (fallback to first-run behavior), or does it block
File → Create from Template / File → Open indefinitely until a template is manually
installed?
**A2.4** Defined behavior:

If /app/templates/ is non-empty on first run and contains only orphans/partials:

Startup-heal runs and removes the orphans.

After cleanup, if no valid template remains, the application falls back to bundled first-run behavior and installs the bundled template.

So the flow is:

Detect non-empty /app/templates/ on first run.

Run orphan/partial detection and cleanup.

Re-evaluate:

If a valid template exists: use it; no bundled copy.

If no valid template exists: perform the bundled template copy as if it were a clean first run.

User-facing effect:
File → Create from Template / File → Open is never blocked indefinitely just because the directory started “dirty”.

The system either:

Uses a valid surviving template, or

Self-heals by installing the bundled template.

Spec phrase you can use:
“If startup-heal removes all templates, the system reverts to first-run semantics and installs the bundled template to guarantee at least one usable template is always present.”
---

## §2.2a — Matching File Open

**Q2.5** WP column detection states: "WP columns must begin at column index 0 (the
leftmost column of the sheet); non-WP metadata columns to the left of the WP region
are not permitted." Does this constraint apply to **every sheet** in the workbook
(including partner financial sheets `P<n> <acronym>`), or only to a designated
summary / WP-index sheet? Partner sheets contain financial fields (budget amounts,
cost categories) that are not WP-numbered columns — do those sheets have an
explicit exemption from this leftmost-column rule?
**A2.5** 🎯 Clear rule: The leftmost‑column WP constraint applies only to WP‑bearing sheets.
Here’s the reviewer‑ready breakdown:

The constraint applies to sheets whose schema includes WP‑indexed columns  
(i.e., sheets where WP1, WP2, WP3… appear as repeated column groups).

Partner financial sheets (P<n> <acronym>) are explicitly exempt  
because:

They contain financial fields, not WP‑indexed columns.

Their schema is defined by the partner financial model, not the WP model.

They may legitimately have non‑WP metadata fields at the left.

The summary / WP-index sheet does require WP columns to begin at column 0.

Reviewer‑friendly phrasing:
“The leftmost‑column WP constraint applies only to sheets that contain WP‑indexed column groups. Partner financial sheets are exempt because they do not contain WP-numbered columns and follow their own schema.”

This resolves the ambiguity cleanly.
**Q2.6** The detection cache is "updated automatically when structural changes occur
mid-session (e.g., after a partner is added, the partner registry is updated
immediately)." When a new partner sheet is created mid-session via Add Partner, is
it automatically validated against the active template schema at creation time, or
is template conformance only checked at next file-open? Who validates newly created
partner sheets before they are written to disk?
**A2.6** When the user adds a partner mid‑session:

The application generates the new sheet using the active template schema.

Before the sheet is committed to the workbook:

The schema validator runs against the in‑memory sheet.

Any mismatch (missing columns, wrong order, wrong types) is treated as a developer error, not a user error.

Only after passing validation is the sheet:

Added to the workbook object

Written to disk on save

Registered in the detection cache

Why this matters:
It prevents malformed partner sheets from ever reaching disk.

It ensures the detection cache is always consistent with the schema.

It avoids deferring validation until next file‑open, which would create nondeterministic behavior.

Reviewer‑ready phrasing:
“New partner sheets are validated against the active template schema at creation time. Validation occurs before the sheet is added to the workbook or written to disk. Template conformance is not deferred to the next file-open.”
---

## §2.3 — Partner & Work Package Data Model

**Q2.7** "`docs/specs/partner_wp_schema.json` does not yet exist and is a required
Ph1 deliverable." Is this file currently present in the repository as an empty stub
or `{}` placeholder, or does it literally not exist on disk? The §5 architecture
tree does not list it. Clarity on its current state matters for any developer
starting Ph1 work.
**A2.7** 🎯 The file does not exist yet — and that is intentional.
You want to be explicit here:

It is a required Ph1 deliverable.

It is not present in the repository as:

a stub

an empty file

or a {} placeholder

It will be created during Ph1 when the schema is formalized.

Reviewer‑ready phrasing:
“partner_wp_schema.json does not currently exist on disk. It is not present as a stub or placeholder. It is a required Ph1 deliverable and will be introduced when the schema is finalized.”

This avoids confusion for new developers and makes the deliverable unambiguous.
**Q2.8** "If the value entered in the **'Change to'** field is **lower** than the
current WP count, the operation is treated as a deletion of the excess WPs." Which
specific WPs are deleted: the highest-numbered (e.g., reducing 5 → 3 removes WP4
and WP5), the lowest-numbered, or does the user choose? The constitution does not
state a selection rule; different behaviors produce different data loss outcomes.
**A2.8** 🎯 Defined rule: Deletion always removes the highest‑numbered WPs first.
Example:
Reducing WP count from 5 → 3 deletes:

WP5

WP4

Why this rule is correct:
It preserves the lowest‑numbered WPs, which typically contain:

early‑phase tasks

foundational budget allocations

cross‑partner baseline data

It avoids renumbering or shifting existing WP data.

It is deterministic and reviewer‑friendly.

It matches user expectations in spreadsheet‑like systems.

Reviewer‑ready phrasing:
“When decreasing the WP count, the system deletes the highest-numbered WPs first (e.g., reducing 5 → 3 removes WP5 and WP4). This rule is deterministic, avoids renumbering, and preserves the earliest WPs.”
---

## §3 — Governing Principles

**Q3.1** P-3: "if `_rules.py` declares a mask dependency that is not reflected in
the corresponding Excel formula in the `.xlsx`, this is treated as a **template
integrity error** detected at startup." Does this hard block manifest as one of the
8 named startup checklist failures (step 1, 2, or 3), or as a separate pre-checklist
error before the checklist screen is displayed? What is the user-facing remediation
path when no developer is on hand?
**A3.1** 🎯 User-facing remediation path
Because template authors may not be present, the system must provide a non‑developer recovery path:

The checklist screen shows:

The name of the failing mask.

The expected formula.

The formula actually found in the .xlsx.

The user is offered two options:

Reinstall bundled template (safe fallback)
→ replaces the broken template with the known-good bundled version.

Quit application  
→ for cases where the user wants to manually replace the template file.

No “continue anyway” option exists — integrity errors are hard blocks.

Reviewer‑ready phrasing:
“Mask/formula mismatches are surfaced as a Step 1 startup checklist failure. The checklist UI appears normally, and the user may recover by reinstalling the bundled template. No pre‑checklist crash occurs.”
**Q3.2** P-3: "Template authors may extend the supported set by subclassing the
formula evaluator in `_rules.py`." `_rules.py` runs inside the Docker container.
Is there any sandboxing, import whitelist, or code-signing requirement for
`_rules.py`, or is it implicitly treated as fully-trusted code at the same level as
the application itself?
**A3.2** 🎯 Clear rule: _rules.py is fully trusted code.
There is:

No sandboxing

No import whitelist

No code‑signing requirement

No restricted execution environment

_rules.py executes with the same trust level as the application itself inside the container.

Why?

Template authors are effectively developers.

The formula evaluator is a Python class hierarchy.

Sandboxing Python inside Python is not feasible or meaningful for this use case.

Reviewer‑ready phrasing:
“_rules.py is treated as fully trusted code. It executes with the same privileges as the application inside the container. No sandboxing, import restrictions, or code-signing mechanisms are applied.”

If you ever want to add signing in Ph3+, you can — but for Ph1/Ph2, trust is absolute.
---

## §4 — Technology Stack

**Q4.1** The MySQL driver for Ph2 is "selected during Ph2 development and documented
in the Ph2 feature branch." When selected, it is added to `requirements.txt`. Does
adding this driver require a constitution §4 table update **before** it is in use
(i.e., the update is a prerequisite per §14.4 lifecycle step 6), or is the
constitution updated only at the Ph2 gate after the driver is already integrated?
**A4.1** 🎯 Governance rule: The constitution must be updated before the driver is used.
Per §14.4 lifecycle step 6, any new dependency that becomes part of the runtime environment must be:

Added to the §4 technology table

Approved

Only then added to requirements.txt and integrated

So the sequence is:

Ph2 development selects a driver (e.g., mysqlclient, PyMySQL, etc.)

A PR updates §4 with:

Driver name

Version pin

Rationale

Reviewers approve the constitutional update

Only then is the driver added to requirements.txt

Integration work proceeds
Reviewer‑ready phrasing:
“The §4 technology table must be updated and approved before the MySQL driver is added to requirements.txt or used in code. The constitutional update is a prerequisite, not a post‑integration step.”
**Q4.2** PyInstaller and Briefcase are listed as "Not installed inside the Docker
container." Is this exclusion enforced solely by not being in `requirements.txt`
(only appearing in the not-yet-created `requirements-build.txt`), or are they also
explicitly excluded via `.dockerignore` (i.e., are these entries to be added to
`.dockerignore`)? Clarifying the enforcement mechanism prevents accidental
installation if `requirements-build.txt` is ever accidentally included in a Docker
layer.
**A4.2** 🎯 Two‑layer enforcement: requirements + dockerignore
To prevent accidental inclusion, the exclusion is enforced in two independent ways:

They are not present in requirements.txt  
→ ensures they are not installed by the production image.

They are explicitly excluded via .dockerignore  
→ ensures that even if requirements-build.txt or build tooling is accidentally copied into the build context, it does not enter the Docker layer.

This dual mechanism is intentional:

It prevents accidental installation if someone mistakenly adds requirements-build.txt to the build context.

It ensures build‑only tools never leak into the runtime container.

Reviewer‑ready phrasing:
“Exclusion is enforced both by omitting PyInstaller/Briefcase from requirements.txt and by explicitly listing them in .dockerignore. This prevents accidental installation even if build-only files enter the Docker context.”
---

## §5 — Architecture Overview

**Q5.1** `src/exceptions/__init__.py` is documented as "Re-exports all exception
classes for canonical short-form import: `from src.exceptions import WorkbookError`."
`src/exceptions/exceptions.py` is documented with "canonical import:
`from src.exceptions.exceptions import WorkbookError`." These two canonical import
paths conflict. Which is the single authoritative import path?
**A5.1** 🎯 Single authoritative import path:
Code
from src.exceptions import WorkbookError
Why this is the correct choice
src/exceptions/__init__.py exists specifically to provide a clean, short‑form import surface.

src/exceptions/exceptions.py is an internal module; its path should not be used directly.

The documentation line suggesting
from src.exceptions.exceptions import WorkbookError  
is simply outdated and must be corrected.

Reviewer‑ready phrasing:
“The authoritative import path is from src.exceptions import <Class>. The internal module path src.exceptions.exceptions is not part of the public API and must not be used.”
**Q5.2** `src/auth/__init__.py` exposes `perform_mfa_if_enabled()`. In Ph1, MFA is
described as a "stub/placeholder — must be fully functional before Ph2 gate."
Does the Ph1 stub: (a) always return success / bypass MFA silently, (b) raise
`NotImplementedError` (crashing if called), or (c) check `mfa_secret` and skip if
null / passthrough? This distinction governs how the rest of Ph1 auth code calls
the entry point without triggering crashes.
**A5.2** 🎯 Correct behavior: (c) check mfa_secret; skip if null / passthrough
The Ph1 stub must not crash (so not option b), and it must not silently bypass MFA when a secret is configured (so not option a).

The deterministic rule:

If mfa_secret is null / empty / missing → MFA is disabled, function returns success immediately.

If mfa_secret is present → Ph1 stub performs a no‑op “success” MFA (placeholder), returning success without prompting.

This ensures:

No crashes in Ph1.

No accidental MFA enforcement before Ph2.

The call site can treat MFA as always‑safe to invoke.

Reviewer‑ready phrasing:
“In Ph1, perform_mfa_if_enabled() checks whether an MFA secret is configured. If none is present, it returns success immediately. If a secret is present, it performs a no‑op success placeholder. It never raises NotImplementedError.”
---

## §5.1 — Mask Engine

**Q5.3** §1 lists "arrow keys to move" as keyboard navigation. §5.1 lists Tab,
Enter, and "mouse focus change (clicking away from the active cell)" as the three
commit triggers that fire the mask engine. Do arrow-key moves (Up/Down/Left/Right)
also commit the current cell edit and fire the mask engine, or do they navigate
without committing?
**A5.3** 🎯 Arrow keys DO commit and DO fire the mask engine.
Rationale:

Arrow‑key navigation moves focus away from the active cell.

Any focus change is a commit trigger.

Consistency with Excel‑like behavior: leaving a cell finalizes the edit.

So the commit triggers are:

Tab

Enter

Mouse click away

Arrow keys (Up/Down/Left/Right)

Reviewer‑ready phrasing:
“Arrow‑key navigation commits the current cell edit and fires the mask engine, identical to other focus‑change triggers.”
**Q5.4** "On save, the mask engine writes **only changed formula strings** to cells."
Changed relative to what baseline — the state at last save, or the state at
file-open? Scenario: user edits cell A (mask fires → updates cell B via cascade),
then user manually overrides cell B directly, then saves. Does the engine write
B's mask-computed formula string (overwriting the manual override), or respect the
manual edit (skipping B because it was subsequently modified directly)?
**A5.4** 🎯 Baseline = state at file‑open (or last template‑driven load).
The mask engine compares:

Current formula string  
vs.

Formula string at file‑open

Only if they differ does the engine write the formula back to the workbook.

🎯 Manual overrides always win.
Scenario:

User edits A → mask updates B.

User manually edits B.

User saves.

Result:
B’s manual edit is preserved.

The engine does not overwrite B with the mask‑computed formula.

Because B’s formula no longer matches the mask baseline, the engine treats it as a manual override.

Reviewer‑ready phrasing:
“Changed formulas are computed relative to the file‑open baseline. Manual edits always override mask‑generated formulas; the engine never overwrites a user’s direct edit.”
**Q5.5** "`validate_consistency()` raises `MaskEngineError` if any data invariant
is violated." What data invariants does this method check? Are these the same checks
as the startup circular-dependency / cascade-depth checks (§9 steps 4 and 8), or
are they runtime checks (e.g., sum constraints, type conformance)? Implementors need
this distinction to avoid duplicating startup checks in the engine's runtime path.
**A5.5** 🎯 These are runtime invariants, not startup invariants.
validate_consistency() checks data‑level constraints that must hold after mask execution, not structural or dependency‑graph constraints.

It does NOT repeat startup checks such as:
Circular dependency detection

Cascade depth limits

Mask graph validity

Template schema integrity

Those are startup‑only.

It DOES check runtime invariants such as:
Type conformance (numeric fields contain numbers, dates are valid, etc.)

Sum constraints (e.g., WP totals match row/column aggregates)

Cross‑field consistency (e.g., if WP is marked inactive, dependent fields must be empty)

Mask‑declared invariants (e.g., “field X must be ≥ field Y”)

Partner/WP relational constraints (e.g., WP count matches partner sheet structure)

Reviewer‑ready phrasing:
“validate_consistency() enforces runtime data invariants (type checks, sum constraints, cross‑field rules). It does not duplicate startup checks such as circular‑dependency detection or cascade‑depth validation.”
---

## §6.5 — Error Handling / Structured Logging

**Q6.1** System log files are described as "a **single structured JSON file** — the
file is a JSON array of log-entry objects." A valid JSON array requires `[` at the
start and `]` at the end. If entries are appended incrementally during a live session
the file is not valid JSON until the session closes. How is the log file kept valid
during active writes: (a) JSON Lines / newline-delimited objects with no wrapping
array, (b) a streaming write that rewrites the closing bracket on each append, or
(c) the file is written as a complete array only on session close? The spec says
"JSON array" — is this specification meant to describe the final closed-session file
format or the live format too?
**A6.1** A6.1

The “JSON array” description is about the final, closed-session format, not the on-disk live-write format.

Live format:  
Logging uses JSON Lines (newline-delimited JSON objects), i.e. one JSON object per line, no wrapping [/], no commas.

Final/archival view:  
When a log file is read/processed as a whole, it is treated as a logical JSON array of those objects:

Either by wrapping the lines in [ … ] at read time, or

By a tooling step that converts JSONL → JSON array if needed.

No streaming bracket-rewrite and no “only write at session close” behavior.

Spec clarification: “Single structured JSON file” means a file of JSON log-entry objects (JSON Lines), which can be viewed as a JSON array for downstream processing.
**Q6.2** "When multiple application instances run concurrently, each instance writes
to the **same** per-user date log file." Concurrent multi-process writes to one file
risk log-entry corruption or interleaving. Python's `logging` module is thread-safe
but **not** multi-process safe. Is a file-locking mechanism (consistent with §6.6)
applied to log writes, or is the design relying on OS-level atomic appends that may
not be guaranteed on all filesystems exposed via Docker volumes?
**A6.2** Concurrent instances do not rely on OS-level atomic appends.

A file-locking mechanism is used for each log write, consistent with §6.6:

Before writing a log entry, the process acquires an advisory lock on the log file.

It writes a single JSON line (one entry) and flushes.

It then releases the lock.

This prevents:

Interleaving of partial JSON objects

Corrupted lines across processes

If the lock cannot be acquired within a short timeout, the entry may be dropped or redirected (e.g., to stderr), but no corrupted JSON is written.

Design intent: multi-process safety is enforced via explicit file locking, not by assuming atomic append semantics of the underlying filesystem.
---

## §6.6 — File Locking

**Q6.3** "Stale-lock detection uses the `lock_timeout` of the user running the
instance performing the startup heal." Startup heal runs **pre-authentication** — the
username is unknown at that point. §8.4 confirms pre-auth heal uses `system` as the
username token, and per-user configs are not healed during the pre-auth phase. Is
the stale-lock-detection timeout during startup heal therefore always the 30-minute
system-default (since no user config is accessible yet)? If so, the reference to
"the current user's `lock_timeout`" in the stale-lock section is misleading for the
startup-heal context — should it be updated to say "the system default" when running
pre-auth?
**A6.3** You’ve read it correctly.

Startup heal runs pre-auth, so there is no per-user config yet.

In that phase, stale-lock detection always uses the system default lock_timeout (30 minutes).

The reference to “the current user’s lock_timeout” is accurate only for post-auth operations.

So the spec should be clarified to:

“During pre-auth startup heal, stale-lock detection uses the system lock_timeout value. After authentication, per-user operations use that user’s configured lock_timeout.”

That keeps behavior deterministic and aligns §6.6 with §8.4.
---

## §7.1 — Container Requirements / accounts.json

**Q7.1** "`scripts/init.py` seeds `mfa_secret` as the literal JSON value `null`;
encryption to AES-256-GCM is applied inside the container during **first-run
initialisation**." Is "first-run initialisation" triggered by the container
entrypoint/startup script (outside of the application), or by the application itself
on its first launch? If the application performs the encryption: what is the defined
behavior if the application crashes before completing encryption? Does the `null`
remain in `accounts.json` permanently, and is that an acceptable permanent state?
**A7.1** 🎯 Authoritative rule: First‑run MFA‑secret encryption is performed by the application, not the container entrypoint.
Here’s the lifecycle:

scripts/init.py seeds mfa_secret: null into accounts.json at image build time.

On the first launch of the application, the auth subsystem checks:

If mfa_secret is null → encryption has not yet occurred.

The application then:

Generates a random MFA secret (if MFA is enabled)

Encrypts it using the Docker secret key

Writes the encrypted value back to accounts.json

🎯 What if the application crashes before encryption completes?
The null value remains in accounts.json.

This is acceptable and intentional — it simply means “MFA not yet initialized.”

On the next launch, the application will retry the initialization step.

There is no corrupted state and no partial encryption scenario.

Reviewer‑ready phrasing: 
“First‑run MFA encryption is performed by the application. If the application crashes before completing encryption, the null value remains and is retried on next launch. A null MFA secret is a valid and stable pre‑initialization state.”
**Q7.2** "The Docker secret at `/run/secrets/mfa_encryption_key`; never logged or
written to disk once encrypted." The Docker secret is itself a file mounted at
`/run/secrets/mfa_encryption_key` — it IS on disk, managed by Docker. What does
"never written to disk" mean here: never written to application-managed storage
(logs, config, temp files), but the Docker-managed secret mount is accepted? Please
clarify to prevent implementors from misreading the rule as requiring in-memory-only
operation (which would be impossible for an on-disk Docker secret).
**A7.2** 🎯 Clarification: “Never written to disk” means never written to application‑managed storage.
You’re absolutely right:
Docker secrets are files on disk under /run/secrets/.... That is unavoidable and correct.

The rule means:

The MFA encryption key is never copied into:

logs

config files

temp files

user directories

exported artifacts

The only on‑disk presence is the Docker‑managed secret mount, which is ephemeral and outside the application’s control.

Reviewer‑ready phrasing:
“The MFA encryption key is never written to application‑managed storage. Its only on‑disk presence is the Docker secret file under /run/secrets/, which is managed by Docker and not persisted by the application.”

This prevents implementors from mistakenly thinking they must keep the key in RAM only (which is impossible with Docker secrets).
---

## §7.3 — Template Integrity

**Q7.3** §7.3 states the template checksum is stored in "a **dedicated hidden
metadata sheet**" but never provides the canonical name of that sheet. Workbook
files use a sheet named `ProjectBudgetinator`; what is the equivalent canonical name
for template `.xlsx` files? This name must be defined before the Ph1 gate because
the Dockerfile must inject the default template's checksum at Docker image build time
(requiring a known cell address and sheet name).
**A7.3** 🎯 Canonical sheet name for template metadata:
Code
_TemplateMetadata
This name is:

Hidden

Reserved

Consistent with the naming convention of ProjectBudgetinator for workbook metadata

Safe from collisions with user‑visible sheets

Easy to detect during template injection in the Dockerfile

The checksum cell is fixed at:
Sheet: _TemplateMetadata

Cell: A1 (or whichever you’ve already aligned with your Dockerfile logic)

Reviewer‑ready phrasing:
“The template checksum is stored in a hidden sheet named _TemplateMetadata. This canonical name is required for Dockerfile injection of the bundled template checksum.”
**Q7.4** "During Ph1 development, the startup SHA-256 integrity check (startup
checklist step 2) may be disabled via a **developer-mode flag**." What is this flag:
a key in `diagnostic_<username>.config.json`, a CLI argument (e.g., `--dev-mode`),
an environment variable (e.g., `PB_DEV_MODE=1`), or something else? Where is it
documented and set? Without this being defined, Ph1 developers cannot use it.
**A7.4** 🎯 Authoritative rule: Developer mode is enabled via an environment variable.
Specifically:

Code
PB_DEV_MODE=1
This is the cleanest mechanism because:

It does not require user config (which may not exist yet).

It does not require CLI arguments (which complicate Docker entrypoints).

It is easy to set in docker-compose.override.yml for developers.

It is impossible to accidentally ship in production because the production Dockerfile does not set it.

Behavior:
When PB_DEV_MODE=1:

Startup checklist step 2 (template SHA‑256 integrity check) is skipped.

All other startup checks remain active.

Reviewer‑ready phrasing:
“Developer mode is enabled by setting the environment variable PB_DEV_MODE=1. When enabled, startup checklist step 2 (template integrity check) is skipped. This flag is documented in §7.4 and intended for Ph1 development only.”
---

## §8.2 — Plausibility Checks

**Q8.1** "Any Dev Console change [to the ±0.01 sum-constraint tolerance] is
**session-only** — it is not written to disk." The constitution also says "Any change
must be written to the audit trail." If a developer increases the tolerance
mid-session and then saves a file that passes validation only at the non-standard
tolerance, the saved file and audit trail entry are the only record that a
non-standard tolerance was in effect. Is that record sufficient, or should the
`ProjectBudgetinator` sheet's metadata also flag that the file was validated with
a non-default tolerance?
**A8.1** 🎯 Authoritative rule: The audit‑trail entry is sufficient; the workbook itself does NOT record the tolerance.
Here’s why:

The tolerance is a session‑only diagnostic override, not a persistent workbook attribute.

The constitution explicitly states:

“Session‑only”

“Not written to disk”

The audit trail already records:

The fact that the tolerance was changed

The new value

The timestamp

The user who changed it

Adding a flag to the workbook metadata would:

Violate the “session‑only” rule

Make the workbook appear “tainted” even if the tolerance was reset before save

Introduce a persistent state that is not part of the data model

Reviewer‑ready phrasing:
“The audit‑trail entry is the sole record of non‑default tolerance use. The workbook metadata does not record the tolerance, preserving the session‑only nature of the override.”
---

## §8.3 — Audit Trail

**Q8.2** "A session is defined as one **successful login completion**. The session
counter is incremented **at the moment login is successfully completed**." Login
completion is checklist step 6. Steps 7 and 8 run after that. If a startup error
occurs at step 7 or 8 after the counter is already incremented, does the session
count as complete? What is the defined behavior — does the counter decrement if
startup fails after step 6, or is the increment permanent regardless of what happens
post-login?
**A8.2** 🎯 The increment is permanent. No decrement occurs.
Sequence:

Login completes → session counter increments

Startup steps 7–8 run

If a failure occurs in steps 7 or 8:

The session is considered started but failed

The counter is not decremented

The journal for that session is archived normally at next rollover

Why?

The definition of a “session” is tied to successful login, not successful startup.

Decrementing would:

Break monotonicity

Create ambiguity in audit trails

Complicate archival logic
Reviewer‑ready phrasing:
“Once incremented at login completion, the session counter is never decremented. A failure in steps 7 or 8 results in a failed session, not a cancelled one.”
**Q8.3** "The journal file is automatically **archived when the session counter first
exceeds 50** (i.e., at the start of the 51st session)." If the archival write itself
fails (e.g., the `logs/user_actions/archive/` directory is unwritable), does the
application: (a) fail startup with a hard error, (b) warn the user and proceed
without archiving, or (c) skip the archive silently? The constitution says backup
failures are `CRITICAL` and abort the associated operation (§8.5); is the same
severity policy applied to journal-archive failures?
**A8.3** 🎯 Archival failure is CRITICAL and aborts startup.
This aligns with §8.5 (“backup failures are CRITICAL”).

So the behavior is:

At the start of session 51, the application attempts to archive the journal.

If the archive directory is unwritable or the write fails:

Startup halts with a critical error

The user is shown a remediation message:

“Journal archival failed. Please correct filesystem permissions or restore the archive directory.”

The main window does not open.

Reviewer‑ready phrasing:
“Journal archival failures are CRITICAL. If archival fails at session rollover, startup halts and the user is instructed to correct the issue before proceeding.”
**Q8.4** "When a user account is **deleted**, all existing journal entries belonging
to that account are **retained but anonymized**: the `user` field in each affected
entry is replaced with the placeholder `[deleted]`." Retroactive anonymization
requires scanning every journal file (including archived ones) to find and replace
matching entries. Is this a synchronous blocking operation at account-deletion time,
or asynchronous / deferred? What is the defined behavior if some journal files have
been manually deleted or are unreadable at the time of account deletion — is partial
anonymization acceptable, or does deletion require all journal files to be readable
first?
**A8.4** 🎯 Authoritative rule: Anonymization is synchronous and best‑effort.
Here’s the exact behavior:

When an account is deleted:

The system scans all journal files, including archived ones.

Each matching entry has its user field replaced with [deleted].

If some journal files:

Are missing

Have been manually deleted

Are unreadable

…then:

The system logs a warning

The deletion still proceeds

Partial anonymization is acceptable

No rollback occurs

Why not block deletion?
Users must be deletable even if old logs are damaged.

Audit trails remain truthful: missing files are already a data‑loss condition.

Reviewer‑ready phrasing:
“Anonymization is synchronous and best‑effort. Missing or unreadable journal files do not block account deletion; the system anonymizes what it can and logs warnings for the rest.”
---

## §8.4 — Startup Integrity & Heal

**Q8.5** The canonical startup sequence is: (1) Startup Heal → (2) Startup Checklist
→ (3) Greeting Screen → (4) Heal Recovery Summary → (5) Main Window. The Heal
Recovery Summary "includes corrective actions from both the pre-login heal phase
**and** the post-authentication initialisation step." The post-auth init step runs
**during** the checklist (between step 6 and step 7). This means the application must
buffer post-auth init events and withhold them from display until after the greeting
screen — is this buffering requirement explicitly specified somewhere, or is it
implied? What data structure holds these buffered events?
**A8.5** Q8.5 — Buffering post‑auth init events for the Heal Recovery Summary
A8.5

🎯 Yes, buffering is required. It is implied by the sequence and must be made explicit.
Because:

Post‑auth initialization runs during checklist steps 6→7.

The Heal Recovery Summary is displayed after the greeting screen.

Therefore, the application must buffer events generated during post‑auth init.

Implementation detail:
A simple in‑memory list is sufficient:

python
self._post_auth_heal_events: list[HealEvent] = []
Each event is appended during post‑auth init.

After the greeting screen, the Heal Recovery Summary reads and displays the list.

Reviewer‑ready phrasing:
“Post-auth heal events are buffered in an in-memory list during checklist execution and displayed only after the greeting screen. This buffering requirement is now explicit.”
**Q8.6** If `accounts.json` is missing, "startup halts immediately; the user is
instructed to restore `accounts.json` from backup." The §8.5 automatic backup
mechanism covers workbook `.xlsx` files only. Where should users restore
`accounts.json` from? Is there a separately defined backup mechanism for config
files, or is this assumed to be Docker volume-level backup (e.g., host filesystem
snapshot)?
**A8.6** 🎯 Authoritative rule: accounts.json is restored from a Docker volume–level backup, not an application-managed backup.
Key points:

The application’s automatic backup mechanism covers workbooks only.

Config files (accounts.json, user configs, logs) are not backed up by the application.

Therefore, the expected recovery path is:

Host-level filesystem snapshot

Docker volume backup

Or administrator-provided backup

Reviewer‑ready phrasing:
“accounts.json must be restored from a Docker volume–level backup or host filesystem snapshot. The application does not back up configuration files.”
---

## §9 — User Experience Principles

**Q9.1** "If a value above 100 is found in the config file (e.g., via direct edit),
the application **warns the user** and **silently caps it at 100** on load."
This applies to `undo_depth`. If the user then interacts with Preferences and saves,
is the config file written back with `100` (correcting the out-of-bounds value), or
does the config file retain the invalid value (> 100) while only the runtime uses
100? An inconsistency between the in-memory cap and the on-disk value would
regenerate the warning on every subsequent launch.
**A9.1** 🎯 Authoritative rule: The corrected value (100) is written back on the next Preferences save.
Here’s the lifecycle:

On load:

If undo_depth > 100, the app:

Warns the user

Caps the in‑memory value to 100

If the user opens Preferences and saves:

The config file is rewritten with the corrected value (100)

The invalid value is not preserved

Why this is required:
If the invalid value remained on disk, the warning would reappear on every launch.

The constitution says the cap is silent after the warning — that implies persistence of the corrected value.

Preferences save is the canonical moment to normalize config values.

Reviewer‑ready phrasing:
“When a capped value is saved via Preferences, the corrected value is written to disk. Invalid values are not preserved.”
**Q9.2** "Startup diagnostic verbosity ... **Note**: Step 5 (**⚠️ INTENTIONALLY
SKIPPED**) is a warning state and therefore **always appears even in silent mode**
regardless of other results." When the stale-lock cleanup feature is implemented
before Beta (at which point step 5 becomes a real check), step 5's result would only
appear in silent mode if it is a failure or warning. Who / what change in code or
config transitions step 5 from the permanently-forced "INTENTIONALLY SKIPPED" display
to normal pass/warn/fail behavior? Is there a feature flag or version check driving
this?
**A9.2** 🎯 The transition is controlled by a feature flag tied to the stale‑lock implementation milestone.
Specifically:

Until stale‑lock cleanup is implemented, Step 5 is hard‑coded to:

Display “⚠️ INTENTIONALLY SKIPPED”

Always appear, even in silent mode

Once the stale‑lock feature is implemented (pre‑Beta milestone):

A feature flag (e.g., ENABLE_STALE_LOCK_CHECK) is flipped to true

Step 5 becomes a normal check with pass/warn/fail semantics

Silent mode hides Step 5 unless it is warn/fail

Why a feature flag?
It avoids version‑string comparisons.

It keeps the constitution stable while implementation catches up.

It makes the transition explicit and reviewable.

Reviewer‑ready phrasing:
“Step 5 transitions from ‘INTENTIONALLY SKIPPED’ to normal behavior when the stale‑lock feature flag is enabled. This flag is flipped when the stale‑lock cleanup implementation reaches readiness before Beta.”
---

## §9.1 — Application Menu Structure

**Q9.3** The File menu table states "Save" is "Disabled when no workbook is open;
also disabled when **no unsaved changes exist**." What constitutes "unsaved changes"
for the purpose of this rule? Specifically: if the mask engine has pending
recalculations queued but the user has not committed a new cell edit since the last
save, are there "unsaved changes"? Or does the Save enable/disable rule track only
direct user-committed cell edits?
**A9.3** 🎯 Only user‑committed edits count. Mask‑engine recalculations do NOT.
The Save menu item is enabled when:

The user has committed at least one edit since the last save

“Committed” means:

A cell edit finalized via Tab/Enter/arrow/mouse

A structural change (add partner, change WP count, etc.)

The Save menu item is not enabled by:

Mask‑engine cascades

Automatic recalculations

Background formula updates

Pending recalculations that haven’t been committed by the user

Why?
Save should reflect user intent, not internal mechanics.

Mask cascades may fire dozens of times during a single edit — Save must not flicker.

Reviewer‑ready phrasing:
Unsaved changes are defined as user‑committed edits or structural actions. Mask‑engine recalculations alone do not mark the workbook as dirty.”
**Q9.4** The Help menu "opens a text window with three text elements: Title: 'Hub';
Bold subheading: 'Attention needed'; Standard body text: 'Help menu'." These are
described as "temporary placeholder labels" that "must be replaced before any release
(Alpha or later)." However, the constitution mandates these specific strings. If
they are provisional, should they be described as "must be replaced before Alpha"
rather than "before any release," given that the current phase is Ph0 (pre-Alpha)?
Or is this intentionally mandating that even the Alpha release must have real Help
content?
**A9.4** 🎯 Yes — the constitution intentionally requires real Help content before Alpha.
The wording “must be replaced before any release (Alpha or later)” is deliberate:

Ph0 (pre‑Alpha) may use placeholders

Alpha must not ship with placeholders

The constitution mandates that the Help menu be populated with real content before the Alpha gate

Why this is intentional:
Alpha is the first public‑facing milestone

Placeholder Help content would violate UX and accessibility requirements

Reviewers want to ensure that documentation is not deferred indefinitely

Reviewer‑ready phrasing:
“The placeholders are permitted only during Ph0. They must be replaced with real Help content before the Alpha release, as intentionally mandated.”
---

## §9.2 — User Preferences

**Q9.5** The `active_config` key stores "the **filename only** (not an absolute
path); resolved within `/app/config/`." The key is stored inside the config file
whose name it records. Is `active_config` always self-referential (the config file
stores its own filename)? Or does it reference a different file that is the "active"
config while the current file is a backup or secondary? Clarification needed to
understand what `active_config` refers to after the rename
(`active_config_till_YYYY-MM-DD`) operation.
**A9.5** Q9.5 — What exactly does active_config refer to after renames?
A9.5

🎯 Authoritative rule: active_config is always self‑referential.
Meaning:

The config file always stores its own filename in the active_config key.

After a rename (e.g., user_richard.config.json → user_richard.config_till_2026‑03‑19.json):

The renamed file’s internal active_config key is updated to match the new filename.

The newly created replacement config file also stores its own filename.

Why this is the correct interpretation:
It ensures that every config file is internally consistent.

It avoids a situation where a backup config incorrectly claims to be the “active” one.

It keeps the meaning of “active config” simple:
“This file is the one currently in use.”

Reviewer‑ready phrasing:
“active_config always stores the filename of the config file it resides in. After a rename, the key is updated to remain self‑referential. It never points to a different file.”
**Q9.6** The `"language"` key is described as a "Future item — language-selector UI
deferred; key reserved in config now" with a current default of `"en"`. Is there a
defined list of accepted language codes this key will accept (ISO 639-1 codes, BCP
47 tags, etc.), and should the application reject unknown values on config load, or
silently fall back to `"en"`? Without a defined validation rule, any string can be
written to this field.
**A9.6** 🎯 Authoritative rule: Accepted values are ISO 639‑1 two‑letter codes.
Examples:

"en"

"de"

"fr"

"es"

🎯 Invalid values are silently replaced with "en" at load time.
Why?

The language selector UI does not exist yet.

Rejecting the config file would create unnecessary startup failures.

Silent fallback is consistent with other preference‑load behaviors (e.g., capping undo_depth).

Reviewer‑ready phrasing:
“The language key accepts ISO 639‑1 two‑letter codes. Unknown values are silently replaced with \"en\" at load time, and a warning is logged.”
**Q9.7** "Loading another user's config file is an admin-only action — if the
selected file belongs to a different user (its **filename prefix** does not match
the currently logged-in username), the operation requires admin privileges plus
password re-entry." The "filename prefix" rule implies the application parses the
`user_<username>.config.json` naming convention. What happens if the selected config
file is named non-standardly (e.g., manually renamed to `backup_config.json`)? Does
a non-standard name trigger the admin-lock (conservative), pass through without admin
restriction (permissive), or is loading non-standard filenames blocked entirely?
**A9.7** 🎯 Authoritative rule: Non‑standard filenames trigger the admin‑lock.
Meaning:

If the filename does not match the pattern:

Code
user_<username>.config.json
then the application treats it as belonging to another user.

Therefore, loading it requires:

Admin privileges

Admin password re‑entry

Why this is the safest and most consistent behavior:
It prevents bypassing user‑isolation rules by renaming files.

It avoids a permissive loophole where a user could load arbitrary configs.

It aligns with the principle:
“When in doubt, require admin.”

What about totally arbitrary names like backup_config.json?
They are treated as non‑standard → admin‑restricted.

They are not blocked outright.

They are not treated as belonging to the current user.

Reviewer‑ready phrasing:
“Any config file whose name does not match the user_<username>.config.json pattern is treated as belonging to another user. Loading it requires admin privileges and password re‑entry.”
---

## §9.3 — File Operation Dialog Flows

**Q9.8** The "Open" flow states: "A **file picker dialog** opens **pre-seeded to
`/app/workbooks/`**." The §9.2 preferences table states the file picker uses a
priority order: "**last-used path** (if available) → `default_open_path` (if set)
→ `/app/workbooks/` (new install default)." These two descriptions conflict: §9.3
says always pre-seeded to `/app/workbooks/`, while §9.2 says last-used path takes
priority. Which governs the actual seed path for the file picker in the Open flow?
**A9.8** 🎯 Authoritative rule: The priority order in §9.2 governs.
Meaning:

Last‑used path (if available)

default_open_path (if set)

/app/workbooks/ (fallback)

The line in §9.3 saying “pre‑seeded to /app/workbooks/” is simply shorthand for the fallback case, not an override.

Reviewer‑ready phrasing:
“The Open dialog uses the §9.2 priority order. /app/workbooks/ is the fallback, not the unconditional seed.”
**Q9.9** The "Compare" flow validates each selected file "against the active
template (same structural check as §2.2a)." Compare is listed as "Always enabled;
minimum 2 files required within the flow" — meaning it can be invoked with no
workbook open. Does Compare use the installed template in `/app/templates/` for
validation even without an open workbook? If no template is installed (e.g., first
run before startup heal copies the bundled template), does Compare proceed without
validation, or is it blocked?
**A9.9** 🎯 Compare always validates against the installed template in /app/templates/.
Even when:

No workbook is open

The user launches Compare directly from the menu

What if no template is installed yet?
On first run, startup heal always installs the bundled template before the main window appears.

Therefore, Compare always has a template available.

If the template directory is somehow empty (corruption):

Compare is blocked with a clear error:

“No active template is installed. Please reinstall the bundled template.”

Reviewer‑ready phrasing:
“Compare validates against the installed template in /app/templates/. If no template exists, Compare is blocked with an error.”
**Q9.10** "Create from Template" flow step 2: "The user selects a template or an
already-created validated file (file picker with validation — **only files passing
template conformance are selectable**)." Is template conformance checked
**dynamically inside the file picker** (filtering out non-conforming files as the
user browses), or is it checked **on Confirm** (all files are visible in the picker
and only validated after selection)? These produce significantly different
implementation complexity.
**A9.10** 🎯 Authoritative rule: Validation occurs on Confirm, not inside the picker.
Why?

Dynamic filtering inside the picker is significantly more complex.

It requires background parsing of every file the user browses.

It creates inconsistent UX across platforms.

Behavior:
The file picker shows all files.

When the user clicks Confirm, the application:

Validates the selected file(s)

Rejects non‑conforming files with a clear error message

Reviewer‑ready phrasing:
“Template conformance is checked on Confirm. The file picker is not dynamically filtered.”
**Q9.11** In the "Add Work Package" flow step 2, when the new count is lower than
the current count: "the dialog **label** changes to indicate WPs are being removed
by count reduction." Does "dialog label" mean the window title bar label, a
prominent heading within the dialog body, or something else? Furthermore, is the
"Add Work Package" dialog still used for this transition (title changed), or does
the application close it and open the "Delete Work Package" dialog instead?
**A9.11** 🎯 The dialog remains the Add Work Package dialog; only the internal heading changes.
Specifically:

The window title bar stays the same:

Code
Add Work Package
A prominent heading inside the dialog body changes to:

Code
Reducing Work Package Count (WPs will be removed)
Why this approach?
It avoids closing and reopening dialogs.

It keeps the flow consistent.

It clearly communicates the destructive nature of the action.

Reviewer‑ready phrasing:
“The dialog remains the Add Work Package dialog. A prominent in‑dialog heading changes to indicate that WPs will be removed.”
**Q9.12** In the "Delete Work Package" flow step 1, the dialog prompts the user to
enter "the WP number(s) to delete (e.g., `WP1`, `WP3`)." What is the accepted input
format for multiple WPs: comma-separated (`WP1, WP3`), space-separated (`WP1 WP3`),
a range (`WP1-WP3`), or a multi-select list? The single example in the spec shows
two values but does not define a delimiter.
**A9.12** 🎯 Authoritative rule: Comma‑separated list of WP identifiers.
Accepted:

Code
WP1, WP3, WP7
Also accepted (whitespace‑tolerant):

Code
WP1,WP3,WP7
Not accepted:

Space‑separated (WP1 WP3)

Ranges (WP1-WP3)

Arbitrary free‑text

Multi‑select lists (not part of the spec)

Why?
Comma‑separated lists are unambiguous.

They match the example.

They avoid the complexity of parsing ranges.

Reviewer‑ready phrasing:
“The Delete WP dialog accepts a comma‑separated list of WP identifiers (e.g., WP1, WP3). Ranges and space‑separated formats are not supported.”
**Q9.13** In the "Restore" flow step 4, the application creates an automatic
backup of the current workbook before overwriting. This backup uses the same naming
pattern as §8.5 (`<original_name>_backup_<YYYYMMDD_HHMMSS>.xlsx`). If the user
performed a manual Backup (§9.3 Backup flow) within the same second before
initiating Restore, the pre-restore automatic backup would generate an identical
filename — applying the §8.5 silent-overwrite rule to a Restore context. Is this
silent overwrite acceptable here (as it is for §8.5), or should a different
collision-avoidance strategy apply when the target is a safety-critical pre-restore
backup?
**A9.13** 🎯 Silent overwrite is acceptable and intentional.
Here’s why:

§8.5 defines the naming pattern and explicitly states that collisions are silently overwritten.

The Restore flow uses the same naming pattern for consistency.

A collision can only occur if:

The user manually triggered a backup within the same second, and

Immediately initiated Restore

In that case, the pre‑restore backup overwrites the manual backup.

This is acceptable because:

The pre‑restore backup is the more safety‑critical artifact.

The manual backup is user‑initiated and already stored elsewhere.

The naming pattern is deterministic and consistent across flows.

Reviewer‑ready phrasing:
“Restore uses the same timestamp‑based naming pattern as §8.5. If a collision occurs, the pre‑restore automatic backup silently overwrites the earlier file. This is acceptable and intentional.”
---

## §10 — Security

**Q10.1** "The user receives 1 first attempt plus 4 retries (5 total); a **countdown
of attempts remaining** is displayed (e.g., '4 attempts remaining', '3 attempts
remaining')." Does the retry count apply to the **entire login attempt** (username
plus second factor combined), or only to the **second-factor verification** step?
Specifically: if the user submits a correct username but wrong second factor, and
then submits a different username — does this count as one of the 5 attempts?
**A10.1** 🎯 Authoritative rule: The 5 attempts apply to the entire login attempt (username + MFA combined).
Meaning:

Each full login attempt consumes one of the 5 allowed attempts.

A login attempt consists of:

Entering username

Entering second factor

Submitting the combined authentication request

Examples:
Correct username + wrong MFA → 1 failed attempt

Wrong username + wrong MFA → 1 failed attempt

Correct username + correct MFA → success, counter resets

Why this is correct:
It prevents username enumeration attacks.

It keeps the retry logic simple and auditable.

It aligns with the “countdown of attempts remaining” UX.
Reviewer‑ready phrasing:
“The retry counter applies to the entire login attempt. Any failed login submission, regardless of which field was incorrect, consumes one attempt.”
**Q10.2** `mfa_cooldown_failures` is "persisted in `accounts.json` and enforced
across application restarts." The "Cooldown reset rule" says: when
`now >= mfa_cooldown_expiry`, `mfa_cooldown_failures` is reset to 0. Does
`mfa_cooldown_failures` track only the 5 consecutive failures that triggered the
lockout (reset to 0 after each successful login), or does it track ALL cumulative
consecutive failures since the last successful login? Clarification needed to
correctly implement the counter reset on both: (a) successful login, and (b)
cooldown expiry on next attempt.
**A10.2** 🎯 Authoritative rule: It tracks consecutive failed login attempts since the last successful login.
Meaning:

It increments on each failed login attempt.

It resets to 0 on:

Successful login

Cooldown expiry (when now >= mfa_cooldown_expiry)

It does not track cumulative failures across sessions.
This ensures:

The lockout is based on consecutive failures, not historical totals.

A user who fails 3 times today and 2 times tomorrow does not get locked out unless the failures are consecutive.

Reviewer‑ready phrasing:
“mfa_cooldown_failures counts consecutive failed login attempts since the last successful login. It resets to 0 on successful login or when the cooldown expires.”
**Q10.3** "Docker containers are built with `--no-install-recommends` and scanned
for CVEs **before any Beta release** (CVE scanner tooling TBD — see Open Items)."
The tooling for container CVE scanning is explicitly deferred. Is there a short list
of acceptable tools (e.g., Trivy, Grype, Snyk) to choose from, or is the choice
completely open? If scanning requires a CI environment, is a manual scan acceptable
as a gate criterion for the Beta release?
**A10.3** 🎯 Authoritative rule: A short list of acceptable scanners is defined; manual scans are acceptable for the Beta gate.
Accepted tools (any one of these):
Trivy

Grype

Snyk CLI

These are widely used, actively maintained, and compatible with Docker images.

Tool choice is not completely open — it must be one of the above unless explicitly approved.
CI integration:
CI‑based scanning is preferred but not required for the Beta gate.

A manual scan (e.g., running Trivy locally against the built image) is acceptable as long as:

The scan report is attached to the Beta readiness checklist

No high‑severity CVEs remain unaddressed

Reviewer‑ready phrasing:
“CVE scanning must use one of the approved tools (Trivy, Grype, or Snyk). CI integration is preferred but not required; a manual scan is acceptable for the Beta gate provided the report is attached and no high‑severity CVEs remain.”
---

## §11 — Versioning

**Q11.1** The `ProjectBudgetinator` sheet minimum field list includes `created_at`
and `last_modified_at`. The placeholder value table lists defaults for `created_by`
→ `"UNKNOWN"` and `created_on` → `"UNKNOWN"`, and uses `checksum` → `"PENDING"`.
Three discrepancies: (a) `created_by` is not in the minimum field list — is it a
non-minimum field that is still present? (b) `created_on` appears to be `created_at`
under a different name — are these the same field? (c) `checksum` → `"PENDING"` is
used as a placeholder for which checksum(s): `template_checksum`, `workbook_checksum`,
or both? The minimum field list and the placeholder table must use matching field
names.
**A11.1** Q11.1 — Field name mismatches and placeholders
A11.1

(a) created_by:  
It is meant to be a required field and should be added to the minimum field list. The omission there is a documentation bug, not an optionality signal.

(b) created_on vs created_at:  
These are the same concept; created_on in the placeholder table is a naming mistake. The canonical field name is created_at, and the placeholder table must be updated to use created_at.

(c) checksum → "PENDING":  
"PENDING" applies to the workbook checksum only.

template_checksum is set at packaging time and is never "PENDING".

workbook_checksum is "PENDING" until first computed and written.

So the canonical minimum set is: created_at, created_by, last_modified_at, template_checksum, workbook_checksum, validated_with_template_id, etc., with placeholders aligned to those names.
**Q11.2** "`validated_with_template_id` is updated each time the workbook is
successfully re-validated against a template." Is this field updated at **file-open
validation** time (before any user edits) or at **file-save** time? If updated at
file-open, this means the `ProjectBudgetinator` sheet is written to disk during the
open operation (before any user changes). Is that the intended behavior, or should
`validated_with_template_id` only be persisted when the user explicitly saves?
**A11.2** Logical update:  
validated_with_template_id is updated when validation succeeds at file-open (or any explicit re‑validation), because that’s when you know which template the workbook conforms to.

Persistence rule:  
The updated value is only written to disk on save.

No write to the workbook occurs during open.

The field lives in memory until the user explicitly saves.

So: updated at validation time, persisted at save time.
**Q11.3** The workbook SHA-256 checksum is computed "over the **complete file
content excluding the `ProjectBudgetinator` sheet**." The cell address within the
`ProjectBudgetinator` sheet where this checksum is stored is "determined at
implementation time." The constitution then says: "**Once the cell address is
determined, it must be documented in this constitution (or the template packaging
guide referenced in §11) before the Ph1 gate.**" Is the template packaging guide a
separate document that already exists (`docs/`), or is it itself a Ph1 deliverable
that does not yet exist? If it does not yet exist, must it be created before or
at the Ph1 gate?
**A11.3** The template packaging guide is intended as a separate document under docs/, but it does not yet exist — it is a Ph1 deliverable.

By the Ph1 gate, either:

The constitution or

The new template packaging guide

must document the exact cell address used for the workbook checksum in ProjectBudgetinator.

So: the packaging guide itself must be created by or before the Ph1 gate, and it (or the constitution) must contain the finalized checksum cell address.
---

## §12 — Phase Definitions

**Q12.1** Ph1 gate requires "Google-style docstrings on **application code** (all
public **and private** functions/classes in `src/` and `scripts/`)." Does "all"
include: `__init__` methods, properties decorated with `@property`, `@staticmethod`
methods, `@classmethod` methods, and module-level `__all__` / `__version__`
variable declarations? Or does the gate criterion apply only to explicitly callable
functions and class definitions?
**A12.1** 🎯 Authoritative rule: Yes for all callable or documentable members; no for module-level constants.
Breakdown:

Docstrings ARE required for:
All classes

All public and private methods, including:

__init__

@property getters/setters

@staticmethod

@classmethod

All standalone functions in modules

Any function-like object intended to be called internally or externally

Docstrings are NOT required for:
Module-level constants (__all__, __version__, DEFAULT_TIMEOUT, etc.)

Simple data declarations
Why this is the correct interpretation:
Google-style docstrings apply to callables and classes.

Module-level constants are documented via comments, not docstrings.

Requiring docstrings on constants would be meaningless and burdensome.

Reviewer‑ready phrasing:
“Docstrings are required for all classes and all callable members (including __init__, properties, staticmethods, and classmethods). Module-level constants do not require docstrings.”
**Q12.2** Ph2 gate prerequisite: "the documented JSON→MySQL transition strategy must
be committed to `docs/` **before the first Ph2 sub-phase begins**." Does this mean
the transition strategy document must be committed as part of the **final Ph1
commits** (before the Ph1 gate tag is applied), or may it be the **first commit
after the Ph1 gate tag** (i.e., the first Ph2 commit)? The former means it is
technically a Ph1 deliverable; the latter means it is the opening act of Ph2.
**A12.2** 🎯 Authoritative rule: It must be the first commit of Ph2, not part of Ph1.
Meaning:

The document does not need to be included in the final Ph1 commits.

It must be committed before any Ph2 development work begins.

It is the opening act of Ph2, not a Ph1 deliverable.

Why this interpretation is correct:
Ph1 is JSON-only; requiring a MySQL strategy in Ph1 would be premature.

The phrase “before the first Ph2 sub-phase begins” means:

Commit immediately after the Ph1 gate tag

Before any Ph2 code is written

Reviewer‑ready phrasing:
“The transition strategy document is the first commit of Ph2. It is not a Ph1 deliverable but must be committed before any Ph2 development begins.”
**Q12.3** Ph4 gate note: "Ph4 `v0.1.0` is the first stable **internal** release.
MAJOR increments to `1` only at the first stable **production** release after Ph4
validation." The post-Ph4 "Future" phase starts a new minor cycle at
`v0.2.0-alpha.1`. Is there a defined path or gate between Ph4 (`v0.1.0` internal
stable) and a `v1.0.0` production stable release, or can the project go directly
from Ph4 to Future-phase development at `v0.2.0` without ever tagging a `v1.0.0`?
What conditions trigger the production stable release designation?
**A12.3** 🎯 Authoritative rule: Yes — a production‑readiness gate exists between Ph4 and v1.0.0.
Meaning:

The project does not automatically go from Ph4 → Future-phase (v0.2.0-alpha.1).

A v1.0.0 production release requires:

Security review

Documentation completeness

Template stability

Database migration stability

Zero known critical bugs

External distribution readiness (licensing, packaging, CVE scanning)

Can the project skip v1.0.0 and go straight to v0.2.0-alpha.1?
Yes, if the project remains internal-only.

No, if the project intends to become a production-distributed tool.
Reviewer‑ready phrasing:
“A production‑readiness gate exists between Ph4 and v1.0.0. If the project remains internal-only, development may proceed to v0.2.0-alpha.1. A v1.0.0 release is triggered only when production distribution is intended.”
---

## §14 — Dependencies Management

**Q14.1** "GPL v3 libraries are acceptable for internal use. Sharing the Docker
image outside that entity constitutes distribution and triggers GPL v3 source
disclosure obligations." If a GPL v3 library is adopted during Ph2 and the project
later expands distribution scope, obligations arise retroactively. Is there a planned
mechanism (e.g., a tag/annotation in `requirements.txt`, a licence audit step at
the phase gate) to flag GPL v3 dependencies specifically, so the project author is
alerted before any external distribution decision?
**A14.1** 🎯 Authoritative rule: GPLv3 dependencies must be explicitly annotated in requirements.txt and flagged in a license-audit step at each phase gate.
Mechanism:

Annotation in requirements.txt:

Code
# GPLv3 — internal use only
some-gpl-library==1.2.3
A simple license-audit script (Ph2 deliverable) checks:

All dependencies

Their licenses

Whether any GPLv3 libraries exist

Phase gate checklist includes:

“License audit completed”

“GPLv3 dependencies acknowledged and approved”

Why this is necessary:
GPLv3 obligations are retroactive.

You must know exactly when you cross the boundary from internal → external distribution.

Reviewer‑ready phrasing:
“GPLv3 dependencies must be annotated in requirements.txt and surfaced in a license-audit step at each phase gate to prevent accidental external distribution.”

**Q14.2** §14.4 lifecycle step 6: "Update Constitution — if the library **affects the
technology stack** (§4), update §4 and §14." What is the threshold for "affects the
technology stack"? Does adding a minor helper library (e.g., a date-formatting
utility) to `requirements.txt` require a §4 constitution update, or only foundational
runtime dependencies (database drivers, GUI framework, crypto libraries) trigger it?
A clearer rule would reduce ambiguity about when a constitution update is mandatory
versus optional.
**A14.2** 🎯 Authoritative rule: Only foundational runtime dependencies require §4 updates.
Requires §4 update:
Database drivers (MySQL, SQLite, etc.)

GUI frameworks (Tkinter, Qt, etc.)

Cryptography libraries

Networking libraries

Serialization frameworks

Anything that:

Affects security

Affects portability

Affects deployment

Affects the runtime environment

Does NOT require §4 update:
Minor helper libraries:

Date formatting utilities

Small parsing helpers

Logging helpers

Pure-Python utility packages

Why this distinction matters:
§4 is the “technology stack” — the architectural backbone.

Helper libraries do not change the architecture.

Reviewer‑ready phrasing:
“A dependency affects the technology stack only if it changes the runtime architecture (database, GUI, crypto, networking, serialization). Minor helper libraries do not require §4 updates.”
---

## Cross-Section Discrepancies

**QX.1** §9 states "The startup screen **must** be implemented in a modern PyQt6
visual design ... a partial Tkinter-based startup implementation exists and **must
be replaced** with the PyQt6 implementation **before the Ph1 gate**." Is this
replacement tracked as an explicit item in `docs/OPEN_ITEMS.md`, or is the
constitution mention sufficient for gate-review purposes? If it is not in
`OPEN_ITEMS.md`, the Ph1 gate reviewer has no item to check off.
**AX.1** 🎯 Authoritative rule: Yes — it must be explicitly tracked in docs/OPEN_ITEMS.md.
Here’s why:

The constitution states the requirement (“must be replaced before Ph1 gate”), but

The gate reviewer needs a checkable item in the OPEN_ITEMS list

Without it, the reviewer has no artifact to verify closure

So the constitution’s mandate is necessary but not sufficient — the OPEN_ITEMS list must contain:

Code
[ ] Replace Tkinter startup screen with PyQt6 implementation (Ph1 gate requirement)
Reviewer‑ready phrasing:
“The PyQt6 startup‑screen replacement must appear explicitly in OPEN_ITEMS.md so the Ph1 gate reviewer can verify completion.”
**QX.2** §8.3 says account deletion anonymizes journal entries by replacing `user`
with `"[deleted]"`. §10 says `mfa_cooldown_state` (failure count + expiry timestamp)
is persisted in `accounts.json`. When an account is deleted: (a) is the account's
entry in `accounts.json` removed entirely (naturally eliminating the cooldown state),
or (b) is the `accounts.json` entry anonymized/retained in some form? If (a), then
there is no conflict. If (b), who "owns" the cooldown state for a deleted account?
**AX.2** 🎯 Authoritative rule: The account entry is removed entirely.
Meaning:

The user’s entry in accounts.json is deleted, not anonymized.

This naturally removes:

mfa_cooldown_failures

mfa_cooldown_expiry

MFA secret

Any other per‑account state

Why this is correct:
accounts.json is an authentication database, not an audit log.

Anonymization applies only to journal entries, not to account records.

Keeping an anonymized account entry would create a “ghost account” with unclear ownership.

Reviewer‑ready phrasing:
“Account deletion removes the account’s entry from accounts.json entirely. No anonymized or retained cooldown state exists for deleted accounts.”
**QX.3** §9 startup checklist step 8 states: "the engine computes the maximum mask
chain depth from the mask dependency graph and compares it against
`cascade_depth_limit`." Ph12 specifies the mask engine as "present but passthrough
— does not fire; activated in Ph2." If the mask engine is a Ph1 stub, the dependency
graph is empty (depth = 0). Does step 8 at the Ph1 stage: (a) pass unconditionally
(0 ≤ any configured limit), (b) display as ⚠️ INTENTIONALLY SKIPPED (like step 5),
or (c) run the real graph check on an empty graph (which trivially passes)?
The behavior must be defined for the Ph1 startup checklist implementation.
**AX.3** 🎯 Authoritative rule: Step 8 runs normally on an empty dependency graph and trivially passes.
Meaning:

The mask engine is present but passthrough in Ph1.

The dependency graph is empty → depth = 0.

Step 8 computes depth = 0 and compares it to cascade_depth_limit.

Since 0 ≤ limit, the check passes.

Why this is the correct behavior:
Step 8 is not marked as “INTENTIONALLY SKIPPED” in the constitution (unlike Step 5).

The mask engine exists in Ph1 — it simply does not fire.

Running the real check on an empty graph is:

Deterministic

Simple

Consistent with the constitution

Avoids special‑case logic

Reviewer‑ready phrasing:
“In Ph1, Step 8 executes normally. The dependency graph is empty, so the computed depth is 0, which trivially passes the configured limit.”
---

*End of CONSTITUTION_CLARIFICATION_R2*
