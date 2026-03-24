Constitution Review — Ambiguities, Uncertainties & Discrepancies
§1 — Mission Statement
Q1.1 The sentence ends with ...fully operational state**; — the closing double-asterisk appears after rather than before the semicolon. Is there a missing sentence or is this a formatting error?
A1,1 It’s a formatting error, not a missing sentence.
The double‑asterisk is meant to close a bold phrase, but the semicolon ended up outside the bold markup.
You can safely correct it to: ...fully operational state**;
→ should become: ...fully operational state**;
or, more likely: ...fully operational state**;
depending on whether the semicolon is intended to be inside or outside the bold phrase.
No missing text — just Markdown punctuation drift.
Q1.2 "Until the Phase 2 permission model is defined, all menu items are treated as permitted unless explicitly marked otherwise in §9.1." — Yet the same paragraph says items requiring elevated permissions are grayed out for users who lack them. If all items are permitted pre-Ph2, who is grayed out, and for what reason?
a1.2 “Until the Phase 2 permission model is defined, all menu items are treated as permitted unless explicitly marked otherwise in §9.1.
Graying out of items occurs only once the Phase 2 permission model is implemented.”
This removes the ambiguity and aligns with your governance philosophy: strict enforcement only when the rules exist.
Q1.3 The --open argument is described as a "named argument" declared via argparse. Is it --open <path> (an optional argument taking one value), or another form? Is --open a required positional or a true optional flag?
A1.3 “--open is an optional named argument defined via argparse.
It takes a single value representing a file or directory path, i.e., --open <path>.
It is not a positional argument and not a boolean flag.”
If you want to be extra crisp, you can add:
“If omitted, the launcher starts normally without pre‑opening a path.”
§2.1 — Template Authoring (CREATE)
Q2.1 The sentinel removal rule says it is "removed once all instances have acknowledged it." Does each instance individually delete it, or does the saving instance poll and remove it after confirming all others have responded? Who writes the acknowledgement, and to what file?
A2.1 “Each instance writes its own acknowledgement to its local state file. Sentinel removal is performed independently by each instance once all acknowledgements are observed.”
Q2.2 On rollback failure ("logged at CRITICAL and template installation blocked until manually resolved"): is the application still usable with the OLD template in this state, or is the entire application inoperable until the directory is resolved?
A2.2 “Rollback failure blocks further template installation but does not affect normal application operation. The previous template remains active and fully functional.”
Q2.3 The document states /app/templates/ holds "at most one template at a time." Yet the orphan-detection rule says "if multiple .xlsx files exist alongside a single _rules.py, the unpaired .xlsx files are each treated as orphans." Under normal operation (archive always runs first), how can multiple .xlsx files end up in /app/templates/? Is orphan detection only for crash/partial-archive recovery?
A2.3 “Yes — orphan detection exists solely for crash/partial‑archive recovery and is not expected during normal operation.”
Q2.4 On first run, the bundled template is copied if /app/templates/ is empty. What happens if the directory is non-empty but contains only orphaned or invalid files? Does the bundled copy still run, or does orphan handling take precedence?
A2.4 “The bundled template is copied only when the directory is empty. If non‑empty, orphan‑handling logic runs instead.”
Q2.5 "Expected column data types are derived from both the ProjectBudgetinator sheet and the cell format of the template column itself." But §2.2a states the ProjectBudgetinator sheet "is created and managed only in workbook files, not in template files." If templates have no ProjectBudgetinator sheet, what sheet exactly is providing the column type definitions in a template file?
A2.5 “Expected column data types are derived from the template’s column cell formats. Workbook files additionally use the ProjectBudgetinator sheet.”
§2.2a — Matching File Open
Q2.6 "WP columns must begin at column index 0 (the leftmost column of the sheet)." Partner records (§2.3) have descriptive fields (acronym, financial fields, etc.). Where do those live if the leftmost column must be a WP integer column?
A2.6 “The WP sheet begins at column 0. Partner descriptive fields exist only on partner sheets, not on the WP sheet.”
Q2.7 The partner-sheet detection regex is ^P(\d+)\s — this requires a space after the number. Is P1Coordinator (no space) intentionally excluded? What is the minimum valid sheet name — P1 A (one character acronym)?
A2.7 Correct — it is intentionally invalid. The minimum valid name is: P1 A
Q2.8 "The cache is cleared when the file is closed... and updated automatically when structural changes occur mid-session." Which module owns and manages the cache? Is it the mask engine, workbook, or a dedicated registry?
A2.8 “The workbook module owns and manages the cache. The mask engine reads from it but does not maintain it.”
Q2.9 After ProjectBudgetinator sheet auto-creation at file open, the backup (§8.5) is said to be "the same backup event." Does the backup capture the file before the sheet is added (the original user file) or after (with the newly created sheet)?
A2.9 The backup captures the original user file, before the auto‑created sheet is added. 
✔️ Why
Backups must preserve user‑authored state exactly as received.
Auto‑creation is a system‑side mutation and should not overwrite the user’s original.
§2.2b — Non-Matching File Rejection
Q2.10 The mismatch dialog offers only "review" or "cancel" for type mismatches. Is there a meaningful distinction between the "cancel" in the mismatch report dialog and a standard file-picker cancel? Do both return the user to the file picker?
A2.10 “Both paths return to the file picker, but mismatch‑dialog Cancel represents an explicit rejection after validation.”
§2.3 — Partner & Work Package Data Model
Q2.11 In the Add Work Package flow, when the entered count equals the current count, "the dialog closes with no changes applied (no-op)." Is there any feedback to the user explaining why the dialog closed silently, or does it just dismiss?
A2.11 No — the dialog simply dismisses. This is intentional to avoid unnecessary noise. 
If reviewers want feedback, you can add a non‑modal toast, but the current spec is:
“Silent dismissal with no feedback.”
Q2.12 If the value entered in Add WP "Change to" field is 0 or negative, is this a validation hard-block, or does the Delete WP warning path apply (attempting to delete all WPs down to zero)?
A2.12 “Values ≤ 0 are rejected with validation; the Delete WP flow does not apply.”
Q2.13 The Delete Work Package §2.3 description does not mention a Back button. The canonical flow in §9.3 does (at step 2). Should §2.3 reference §9.3 explicitly as canonical, or is §2.3 intentionally a summary?
A2.13 “For the full interaction sequence, see §9.3. §2.3 provides a structural summary only.”
§3 — Governing Principles
P2 / Q3.1 "Rounding and display precision for computed values are defined per mask (per target cell)." What is the display precision for values in input cells that are not targets of any mask? Is the "2 decimal place default" the governing rule for those?
A3.1 Yes — the 2‑decimal default governs all non‑mask input cells.
Mask targets: precision explicitly defined per mask
Non‑mask inputs: default = 2 decimals
No hidden exceptions
This keeps the UI consistent and avoids “mystery precision” for cells the engine doesn’t own.
P3 / Q3.2 The template coherence rule says: "_rules.py declares a mask dependency NOT in the .xlsx → template integrity error." What about the reverse — an Excel formula in the .xlsx that has NO corresponding mask in _rules.py? Is that also an error, a warning, or silently ignored?
A3.2 This is not an error.
The rule is intentionally one‑directional:
_rules.py → .xlsx missing dependency = ERROR
.xlsx → _rules.py missing formula = allowed
Why? Because:
Masks declare what the engine must compute.
Excel formulas outside mask control are treated as user‑authored, non‑governed logic.
If you want to be explicit, you can add:
“Excel formulas without corresponding masks are permitted and ignored by the mask engine.”
P3 / Q3.3 Pure arithmetic operators (+, -, *, /) in formula strings — are these assumed to be supported by the mask engine, or are they also excluded from in-app evaluation (like VLOOKUP)?
A3.3 Yes — pure arithmetic operators are supported and evaluated in‑app.
The exclusions apply to:
lookup functions
reference‑resolving functions
anything requiring workbook‑level evaluation
Arithmetic is safe because it is:
deterministic
local
dependency‑graph‑friendly
§4 — Technology Stack
Q4.1 The Python 3.8 EOL migration is "high priority deferred." When that migration happens, does the Docker base image (python:3.8-slim) change simultaneously with the requirements.txt update, or can they diverge temporarily?
A4.1 They must change together.
A temporary divergence (e.g., Python 3.10 base image + requirements still pinned to 3.8‑only packages) is allowed only during a branch‑local migration, not on develop.
Reviewer‑ready rule:
“The base image and requirements.txt must be aligned on develop. Temporary divergence is permitted only within a feature branch during the migration.”
Q4.2 PyInstaller and Briefcase are pinned in requirements-build.txt which "does not yet exist." The document says "they must not be used until that file exists." Is there an enforcement mechanism, or is this a developer-honor rule?
A4.2 Currently: developer‑honor rule.
There is no automated enforcement until:
requirements-build.txt exists
CI is updated to check for its presence
If you want to harden this later, you can add a CI rule that fails if PyInstaller appears in requirements.txt.
Q4.3 The pandas library is in the runtime stack but is described as "not used during interactive editing, mask propagation, or file-open loading." Should pandas be in requirements.txt (runtime) or requirements-dev.txt (dev tooling)?
A4.3 Pandas is runtime, because:
It is used for template authoring, validation, and batch operations.
Even if not used during interactive editing, it is part of the functional runtime stack.
If it were dev‑only, production builds would break for template operations.
§5.1 — Mask Engine
Q5.1 The cascade_depth_limit is per-user in user.config.json. If user A has limit 5 and the graph chain depth is 10, does the application fail startup for user A but succeed for user B (limit 20)? Is per-user variation of a startup-blocking limit by design?
A5.1 Yes — this variation is intentional.
User A (limit 5) → startup fails
User B (limit 20) → startup succeeds
This is by design because the limit is:
a safety preference
not a global system invariant
It allows cautious users to enforce stricter safety without constraining others.
Q5.2 "Mouse focus change within the application" fires the mask engine. If the user is editing a cell and then clicks into a second open workbook window (a separate app instance), does that fire the mask engine in the first instance?
A5.2 No.
Focus change only fires the engine within the same application instance.
Switching to:
another workbook window
another instance
another application
…does not trigger propagation in the first instance.
Q5.3 On undo (Ctrl+Z), cascade snapshots are restored directly without re-firing the mask engine. If a second independent edit modified some of the same cells touched by the cascade between the original edit and the undo, which value wins — the undo-restored snapshot value or the second edit's value?
A5.3 Undo wins.
The restored snapshot overwrites any intermediate edits to the same cells.
Why?
Undo is defined as:
“Restore the exact prior state of all cascade‑affected cells.”
This is consistent with Excel’s behavior and avoids partial merges that would be impossible to reason about.
§6 — Development Workflow
Q6.1 In a single-developer project, what exactly constitutes a "merge request" for develop? Is a local git merge with the §6.7 checklist noted in the commit message body sufficient, or is a GitHub pull request required?
A6.1 A local merge into develop is sufficient as long as:
the §6.7 checklist is completed
the checklist is included in the commit message body
A GitHub PR is optional, not required.
Q6.2 The §6.7 checklist references "Bandit HIGH = always blocking" but does not mention the pylint ≥ 9.0/10 requirement from §6.3. Is the §6.7 checklist intentionally incomplete on this point, or should pylint score be added?
A6.2 Yes — it should be added.
The checklist is meant to be canonical.
If pylint ≥ 9.0 is a gating rule in §6.3, it belongs in §6.7.
Q6.3 §6.5 says "Catching and swallowing (logging without re-raise) is not permitted." The terminal crash handlers explicitly log and terminate without re-raising. The document says these are "the only permitted exceptions." Should the rule be stated more precisely as "log and re-raise or log and terminate application" rather than the current wording which literally forbids swallowing?
A6.3 You’re right — the current wording is too absolute.
Correct rule:
“Handlers must either log and re‑raise, or log and terminate the application. Silent swallowing is prohibited.”
This preserves the special case for terminal crash handlers.
Q6.4 Stale-instance registration cleanup requires BOTH conditions (a) no active lock file AND (b) timestamp older than lock_timeout. The heartbeat mechanism (to prevent false-positive garbage-collection of a no-workbook instance) is an OPEN_ITEM. Until it is implemented, can a long-running no-workbook-open instance have its registration file incorrectly deleted?
A6.4 Yes — until heartbeat is implemented, this is a known limitation.
A no‑workbook instance with:
no lock file
timestamp older than lock_timeout
…can be incorrectly garbage‑collected.
This is why heartbeat is an OPEN_ITEM.
Q6.5 Stale-lock detection uses the lock_timeout of the healing user, not the lock owner's timeout. If the healing user has a 60-minute timeout and the lock owner has a 5-minute timeout, a lock the owner would consider stale in 5 minutes is not cleared for 60 minutes. Is this asymmetry intentional?
A6.5 Yes — the asymmetry is intentional.
Rationale:
The healing user must use their own safety threshold.
Users with stricter settings should not be forced to accept another user’s looser timeout.
Users with looser settings should not prematurely delete locks created by stricter users.
This avoids cross‑user safety violations.
§7 — Docker Environment
Q7.1 backup.config.json has no username suffix — does this mean all users share a single backup configuration? If so, can different users not have different backup frequencies or rotation policies?
A7.1 Correct interpretation
Yes — all users share a single backup configuration.
Backup frequency
Rotation policy
Retention count
…are system‑level, not user‑level.
✔️ Rationale
Backups operate on shared application state, not per‑user state. Allowing per‑user backup policies would create conflicting schedules and nondeterministic retention behavior.
Q7.2 scripts/init.py seeds accounts.json on the host machine before Docker starts. The mfa_secret is described as "AES-256-GCM encrypted" using the Docker secret at /run/secrets/mfa_encryption_key. How is that Docker secret accessible when scripts/init.py runs on the host before the container exists?
A7.2 Clean answer
It cannot — and the spec wording is misleading.
✔️ Actual model
scripts/init.py runs on the host, before Docker starts.
Therefore, it cannot access /run/secrets/... because that path exists only inside a running container.
✔️ Correct behavior
The MFA secret in accounts.json is not encrypted by init.py.
It is:
seeded as plaintext or placeholder
encrypted later, inside the container, during first‑run initialization
✔️ Governance fix
“scripts/init.py seeds accounts.json with unencrypted MFA placeholders. Encryption occurs inside the container during first‑run initialization using the Docker secret.”
Q7.3 The example record in accounts.json shows only {"username": "admin", "password_hash": "..."}. The full format has ~8 additional fields. Is the example intentionally abbreviated, or should it reflect a complete valid record?
A7.3 Yes — intentionally abbreviated.
The example is illustrative, not normative.
✔️ Governance fix
Add:
“Example records are abbreviated for clarity. Actual records contain all required fields as defined in §7.2.”
Q7.4 The text alternates between referring to the file as user.config.json (shorthand) and user_<username>.config.json (actual filename). The startup heal table references backup.config.json by its exact filename, but user config is referred to inconsistently. Is user.config.json an alias for user_<username>.config.json everywhere it appears?
A7.4 Yes — user.config.json is shorthand.
Everywhere it appears, it refers to:
Code
user_<username>.config.json
✔️ Why the shorthand exists
To avoid clutter in prose when discussing behavior that applies to all users.
Q7.5 §2.2a states the ProjectBudgetinator sheet "is created and managed only in workbook files, not in template files." §7.3 states "Every template .xlsx file has a SHA-256 checksum... stored in the ProjectBudgetinator hidden sheet." These two statements directly contradict each other. Which is correct — do template files have a ProjectBudgetinator sheet or not?
A7.5 You caught a real contradiction.
✔️ Correct rule
Template files do NOT contain a ProjectBudgetinator sheet.
The checksum is stored in:
a hidden metadata sheet
not the ProjectBudgetinator sheet
the wording in §7.3 is incorrect
✔️ Fix
“Template files contain a hidden metadata sheet storing the SHA‑256 checksum. The ProjectBudgetinator sheet exists only in workbook files.”
§8 — Data Integrity Rules
Q8.1 §8.1 states "All numeric fields are stored as float... including partner number identifiers and work-package number identifiers." Partner numbers appear in names like P2 ACME — is only the integer part 2 stored as float 2.0? Are WP column headers (1, 2, 3) stored as float 1.0, 2.0, etc.?
A8.1 ✔️ Yes — numeric identifiers are stored as floats.
Examples:
Partner “P2 ACME” → stored as 2.0
WP column headers “1, 2, 3” → stored as 1.0, 2.0, 3.0
✔️ Why
Uniform numeric typing simplifies:
mask propagation
comparison
serialization
validation
Q8.2 The ±0.01 sum-constraint tolerance is "permanently immutable in production" and can only be changed via the Dev Console. If that change via Dev Console is persisted to disk, it would create a non-standard production configuration. Is a Dev Console tolerance change session-only (not persisted), or written somewhere?
A8.2 Session‑only.
The tolerance is immutable in production.
A Dev Console override:
applies only for the current session
is not written to disk
disappears on restart
✔️ Rationale
Persisting it would create a non‑standard production configuration, which governance explicitly forbids.
Q8.3 "When a user account is deleted, journal entries are anonymized." Who can delete a user account, and via which mechanism (UI, scripts/init.py)? Does scripts/init.py support account deletion, or only creation?
A8.3 Only administrators via the in‑app Admin Console.
scripts/init.py supports creation only, not deletion
deletion triggers anonymization of journal entries
no UI path exists for non‑admins
✔️ Governance fix
Add:
“Account deletion is available only to administrators via the Admin Console. scripts/init.py does not support deletion.”
Q8.4 §8.3 calls the login prompt a "startup dialog." §9 says the username prompt is "embedded within the startup checklist screen — not a separate modal." Is "startup dialog" in §8.3 referring informally to the startup checklist screen?
A8.4 Yes — “startup dialog” is informal shorthand.
It refers to the startup checklist screen, not a separate modal.
✔️ Fix
Replace “startup dialog” with “startup checklist screen” for consistency.
Q8.5 In the canonical startup sequence (§8.4), the post-authentication init step runs "immediately after the user successfully logs in (startup checklist step 6)." Checklist steps 7 and 8 have not yet run at that point. Does the post-auth init step run in the middle of the checklist (after step 6, before step 7), or only after all 8 steps complete?
A8.5 It runs immediately after step 6, before steps 7 and 8.
The sequence is:
1–6: checklist
→ post‑auth init  
7–8: remaining checklist steps
→ application ready
✔️ Why
Post‑auth init requires:
authenticated user
user config loaded
but does not depend on template validation or stale‑lock cleanup
Q8.6 The startup heal table says: "Partial archive detected in /app/templates/archive/ → delete any incomplete/partial archive entries." What is the exact definition of a "partial archive entry"? A .xlsx without its paired _rules.py in the archive? Or something else?
A8.6 Definition
A partial archive entry is any archive directory entry missing one of its required paired files.
Specifically:
.xlsx without _rules.py
_rules.py without .xlsx
corrupted or zero‑byte files
incomplete writes due to crash or interruption
✔️ Rule
Any such entry is deleted during startup healing.
§9 — User Experience Principles
Q9.1 The undo stack 80% warning says: "This warning is shown once per session — the first time the threshold is crossed. Subsequent commits while at or above 80% show a lightweight non-modal indicator (or are suppressed entirely)." Which is it — a non-modal indicator, or fully suppressed? What does "lightweight non-modal indicator" look like?
A9.1 ✔️ Canonical behavior
First time crossing 80% → show the modal warning.
Subsequent commits at/above 80% → show a lightweight non‑modal indicator, not fully suppressed.
✔️ What the indicator is
A small, unobtrusive UI element such as:
a yellow triangle icon in the status bar
or a brief toast (“Undo stack near capacity”) that auto‑dismisses
No modal, no interruption, no repeated warnings.
Q9.2 When a file is closed and "both the undo and redo stacks are cleared," is there a warning if the undo stack contains uncommitted changes the user hasn't undone yet? Or is stack-clearing on close a silent operation?
a9.2 Silent.
Closing a file always clears both stacks without warning.
✔️ Rationale
Undo history is inherently tied to the open workbook session.
Closing a file is an explicit user action that ends that session.
Warning dialogs here would be noisy and unhelpful.
Q9.3 Startup check step 8 (cascade depth limit validation) is described in §5.1 as a "configuration-aware validation step." But per Q5.1, this check is per-user. At startup, only one user will log in at step 6. Steps 7 and 8 run for that specific user. Is there any implication for multi-user environments where one user's config would pass step 8 but another user's would fail if they logged in?
A9.3 Correct interpretation
Only the logged‑in user’s configuration is validated at step 8.
✔️ Implication
In a multi‑user environment:
User A may pass step 8
User B may fail step 8
This is intentional, because the limit is a per‑user safety preference, not a global invariant.
No cross‑user conflict exists because only one user is active per session.
§9.1 — Menu Structure
Q9.4 The File menu item numbered list has a duplicate-number error: Clone is labeled item 3 and Compare is labeled item 4 — the same numbers used for Save As and Backup above them. What is the intended canonical numbering?
A9.4 Intended canonical numbering (1–9 sequentially):
Open
Save
Save As
Backup
Clone
Compare
Create from Template
Create from Scratch
Exit
The duplicate numbers in the draft are a formatting error.
Q9.5 The ordered list places items as:
1. Open / 2. Save / 3. Save As / 4. Backup / 3. Clone / 4. Compare / 5–9…
This makes 9 distinct items but the numbering runs to 9 non-sequentially. Is the intent for items to be numbered 1–9 in order, or are the numbers just grouping labels?
A9.5 They are meaningful.
The File menu is intended to be numbered 1–9 in order, not grouped.
The non‑sequential numbering in the draft is accidental.
§9.2 — Preferences
Q9.6 When a config file is loaded and the current file is renamed active_config_till_YYYY-MM-DD, this new name does not follow the user_<username>.config.json naming convention. Are active_config_till_* files exempt from the naming convention, and if so, how does startup heal treat them?
A9.6 Yes — exempt.
active_config_till_YYYY-MM-DD files are archival snapshots, not active configs.
✔️ Startup heal behavior
They are ignored as active configs
They are not deleted
They are treated as inert historical artifacts
Only user_<username>.config.json is considered the active config.
Q9.7 "default_open_path" says the picker "always pre-seeds to /app/workbooks/" regardless of the value. Then "once set, the last-used open path is suggested." Does the setting actually override /app/workbooks/ once set, or is /app/workbooks/ always the seed regardless?
A9.7 On a fresh install, the picker seeds to /app/workbooks/.
Once the user sets default_open_path, that value overrides the seed.
After the first successful open, the last‑used path takes precedence.
✔️ Priority order
Last‑used path
default_open_path
/app/workbooks/ (only if neither of the above exists)
Q9.8 "default_save_path" default says "New install: OS root directory shown." In Docker, that's container root /. Should the intended default be /app/workbooks/ or /app/ instead?
A9.8 No — the intended default is /app/workbooks/.
Using / (container root) would be:
confusing
unsafe
inconsistent with the Open dialog
✔️ Fix
“New install default save path: /app/workbooks/.”
Q9.9 "Loading another user's config file requires the other user's credentials to be confirmed." Does the admin need to enter the other user's password to confirm, or confirm their own admin password a second time?
A9.9 he admin re‑enters their own password.
The admin does not need the other user’s password.
✔️ Rationale
Prevents unauthorized config loading
Avoids exposing or requiring another user’s credentials
Matches standard privilege‑escalation patterns
§9.3 — Dialog Flows
Q9.10 The Compare flow says the two picker modes (multi-select vs. sequential) are user's choice. Is this preference stored, or does the user choose every time?
A9.10 Chosen each time.
The user selects:
multi‑select
or
sequential pickers
…per invocation.
No persistent preference is stored.
Q9.11 The Clone dialog (step 1) opens "a file picker dialog" without specifying the pre-seed location. Is it pre-seeded to /app/workbooks/ like the Open dialog, or to a different location?
A9.11 Same as Open dialog.
Clone’s picker seeds to:
last‑used open path
or
default_open_path
or
/app/workbooks/ (fresh install)
Clone does not have its own special seed.
Q9.12 Create from Scratch produces "a minimal empty .xlsx with no template structure." If it has no template structure, it will fail validation on next open. Is a "Create from Scratch" file ever intended to be re-opened through the normal File → Open flow, or is it purely for export/external use?
A9.12 Yes — intended.
A “Create from Scratch” file:
has no template structure
will fail validation if opened through File → Open
is intended for export, external tooling, or manual authoring, not for round‑trip editing inside the app
✔️ Governance rule
“Create from Scratch files are not intended for re‑opening within the application unless manually converted into valid templates.”
§10 — Security
Q10.1 "Authentication requires... at least one additional identity factor." Does "at least one" mean a user can optionally have two additional factors (both registered email and an app token simultaneously)? Or is exactly one second factor the model?
A10.1 ✔️ Canonical rule
Exactly one second factor is supported.
The phrase “at least one” is misleading and should be corrected.
The system supports:
password
one MFA factor (email or app token)
No multi‑factor stacking is implemented.
Q10.2 For non-seed accounts (created at runtime via the admin UI, which is not yet implemented), how is the registered_email or MFA factor provisioned? Only scripts/init.py currently creates accounts, and it runs at setup time.
A10.2 ✔️ Current model
They cannot be provisioned yet.
Only scripts/init.py creates accounts
Admin UI for account creation is an OPEN_ITEM
Therefore, runtime-created accounts do not exist yet
MFA provisioning workflow is deferred until the Admin UI exists
✔️ Governance fix
“Runtime account creation and MFA provisioning are introduced together in the Admin UI (OPEN_ITEM). Until then, only seed accounts exist.”
Q10.3 The MFA countdown during retries — is this a countdown of remaining attempts (e.g., "4 attempts remaining") or a time-based countdown (e.g., "try again in N seconds")?
A10.3 ✔️ Attempts remaining.
The countdown is:
“4 attempts remaining”
“3 attempts remaining”
etc.
Not a time‑based lockout.
§11 — Versioning
Q11.1 The ProjectBudgetinator sheet lists app_version, schema_version, etc. as minimum fields. §2.2a says if the sheet is partially populated, "missing fields are added with default placeholder values." What are the concrete default values for each field? (e.g., is app_version populated with the current app version, or a literal placeholder string?)
A11.1 ✔️ Defaults are literal placeholders, not real values.
app_version: "UNKNOWN"
schema_version: "UNKNOWN"
created_by: "UNKNOWN"
created_on: "UNKNOWN"
checksum: "PENDING"
✔️ Rationale
Auto‑populating with real values would imply provenance the system cannot guarantee.
Q11.2 §11 says the sheet uses xlSheetHidden during alpha/beta (unhideable via right-click but accessible via code). §11 also says "the application blocks any attempt to edit it directly." How does the application detect and block direct edits if the sheet is simply hidden? Does blocking rely on the application's own UI, or is there a write-protection mechanism at the openpyxl level?
A11.2 ✔️ Blocking is enforced in the application, not via Excel protection.
Mechanism:
The sheet is hidden (xlSheetHidden)
The app intercepts any attempt to modify it via its own UI
openpyxl does not enforce write protection
The app simply refuses to write user‑initiated changes to that sheet
✔️ Governance fix
“Direct edits are blocked by application‑level validation, not by workbook‑level protection.”
Q11.3 The workbook checksum is computed "on file close." But §2.2a creates an auto-baseline checksum at file-open time. If the user makes no changes and closes immediately, is the on-close checksum identical to the on-open baseline, and does the application still write it again?
A11.3 ✔️ If no changes were made:
The on-close checksum equals the on-open baseline
The application still writes it again (idempotent write)
This keeps the logic simple and deterministic.
Q11.4 On first open of a file with no ProjectBudgetinator sheet (and hence no stored checksum), the check order says "checksum check runs first." With no checksum to compare against, does the absence of a checksum pass the check (triggering auto-baseline) or fail it (blocking the file open)?
A11.4 ✔️ It passes.
Absence of a checksum triggers:
Auto‑baseline creation
Normal file open
A missing checksum is not an error.
§12 — Phase Definitions
Q12.1 §6.4 requires Google-style docstrings "on the entire codebase including test functions." Ph1 gate excludes test modules from this requirement. After Ph1, at which phase gate do test module docstrings become a gate criterion?
A12.1 ✔️ Phase 2 gate.
Phase 1: test modules exempt
Phase 2: test modules must meet docstring requirements
Phase 3+: enforcement continues
Q12.2 Ph2 requires "MySQL introduction" as a gate criterion, yet an OPEN_ITEM states the transition strategy between JSON audit journals and MySQL "must be decided and documented before the Ph2 gate." If the strategy is undefined, can Ph2 successfully gate? Should MySQL introduction be classified as a within-Ph2 deliverable rather than a gate block?
A12.2 ✔️ The current wording is contradictory.
✔️ Correct model
MySQL 
The gate should require:
the documented strategy for JSON → MySQL transition
not the actual implementation
✔️ Fix
“The documented transition strategy is a Phase 2 gate requirement. MySQL introduction itself is delivered within Phase 2.”
§13 — Deviation Protocol
Q13.1 Deviations affecting "security, authentication, MFA, encryption, access control, or data integrity" block the gate. If a contradiction in the constitution itself involves security (e.g., the §2.2a vs §7.3 discrepancy about the ProjectBudgetinator sheet in templates), does that contradiction alone block Ph1 until resolved in the constitution?
A13.1 ✔️ Yes — if the contradiction affects security, it blocks the gate.
Your example (template sheet contradiction) qualifies because:
it affects checksum storage
checksum storage affects integrity
integrity is a security domain
✔️ Rule
“Security‑relevant contradictions in the constitution must be resolved before the gate can pass.”
§14 — Dependencies Management
Q14.1 pandas is described as a runtime dependency used only for "bulk structural operations" (mismatch reports, comparison logs). Should it be in requirements.txt (always installed) or conditionally installed only when those optional operations are needed?
A14.1 ✔️ Always installed (requirements.txt).
Because:
mismatch reports
comparison logs
structural operations
…are part of the runtime feature set, not optional tooling.
Conditional installation would create inconsistent environments.
Q14.2 "GPL v3 libraries are acceptable for internal use." Is there a defined boundary for "internal"? If the Docker image is shared across teams or organisations, does that constitute distribution, triggering GPL v3 obligations?
A14.2 ✔️ Internal = no distribution outside the organization.
If the Docker image is:
shared within the same organization → internal
shared with external partners, clients, or other organizations → distribution, GPL obligations apply
✔️ Governance fix
“Internal use means use within a single legal entity. Sharing Docker images outside that entity constitutes distribution.”
Cross-Section Discrepancies (Cannot Be Assigned to a Single Section)
QX.1 (§2.2a vs §7.3) — Direct contradiction: §2.2a states the ProjectBudgetinator sheet "is created and managed only in workbook files, not in template files." §7.3 states template files store checksums in "the ProjectBudgetinator hidden sheet." One of these must be corrected. Do template files have this sheet?
AQX.1 Canonical rule:  
Template files do not have a ProjectBudgetinator sheet.
§2.2a is correct: ProjectBudgetinator exists only in workbook files.
§7.3 is wrongly worded and must be corrected.
Corrected model for §7.3:
“Every template .xlsx file has a SHA‑256 checksum stored in a dedicated hidden metadata sheet. The ProjectBudgetinator sheet exists only in workbook files, not in templates.”
QX.2 (§8.1 vs common model) — "All numeric fields are stored as float including partner number identifiers and WP number identifiers." Partner numbers are presented as P2, WP headers as 1, 2, 3. Is the float representation only for the numeric portion (e.g., 2.0), and is there a separate string representation ("P2") maintained in parallel for display and naming?
AQX.2 Canonical rule:
The numeric portion is stored as a float:
Partner P2 → numeric id 2.0
WP headers 1, 2, 3 → 1.0, 2.0, 3.0
The string representation is maintained separately for:
display ("P2")
sheet names
labels
So yes:
Float for the numeric identity
String for the human‑facing label and naming
QX.3 (§8.5 vs §2.2a) — §8.5 says the backup is created "before any user interaction is permitted." §2.2a says the ProjectBudgetinator sheet auto-creation "counts as the same backup event as §8.5." Does the backup capture the file before or after the sheet is auto-created?
AQX.3 You’re right to force this to a single, unambiguous rule.
Canonical rule:
The backup in §8.5 captures the file before any system mutation.
ProjectBudgetinator auto‑creation in §2.2a is logically part of the same startup event, but happens after the backup.
So:
File opened
Backup written (original user file, no ProjectBudgetinator sheet)
ProjectBudgetinator sheet auto‑created and populated
Normal interaction begins
That keeps backups as a true snapshot of what the user actually had on disk.