# Error Codes Registry — ProjectBudgetinator

All `ERR-NNNN` codes assigned in the codebase must have a row in this table.
This file is the **source of truth** for error codes (§6.5 / OPEN_ITEMS Q6.3).

| code | description | trigger_condition | user_facing_message | severity |
|------|-------------|-------------------|---------------------|----------|
| ERR-0000 | Generic application error (base class) | Catch-all; raised when no more-specific subclass applies | "An unexpected error occurred. Please check the log file for details." | ERROR |
| ERR-0100 | Template file error (generic) | Template file is missing, unreadable, or structurally invalid | "The template file could not be loaded. Please verify the file path in Settings." | ERROR |
| ERR-0101 | Required sheet missing from template | `Template.load()` cannot find a mandatory sheet name | "Required sheet '{sheet}' is missing from the template file." | ERROR |
| ERR-0200 | Workbook I/O error (generic) | Workbook open, save, or consistency-check fails | "The workbook could not be opened or saved. Please check file permissions." | ERROR |
| ERR-0210 | Lock conflict — workbook locked | Another instance holds the write lock | "This file is currently open by another user or process." | WARNING |
| ERR-0211 | Lock conflict — stale lock detected | `.lock` file is older than `lock_timeout` and cleanup failed | "A stale lock file was found but could not be removed. Please close all other instances." | WARNING |
| ERR-0300 | MaskEngine error (generic) | Formula propagation engine enters an invalid state | "A formula propagation error occurred. Please save your work and restart." | ERROR |
| ERR-0301 | Circular dependency in mask rules | `MaskEngine.check_circular_dependencies()` detects a cycle | "Circular dependency detected in mask rules: {cycle}." | ERROR |
| ERR-0400 | Validation error (generic) | Input or data fails a domain validation rule | "The entered value is not valid. Please check the field and try again." | WARNING |
| ERR-0401 | Partner acronym format invalid | Partner acronym contains disallowed characters (space, special chars) | "Partner acronym may only contain letters, digits, and hyphens." | WARNING |
| ERR-0410 | Datetime string parse failure | `safe_datetime_parse()` cannot parse the supplied string | "An internal date/time value could not be read. Please contact support." | ERROR |
| ERR-0420 | JSON processing failure | `safe_json_loads()` or `safe_json_dumps()` fails | "An internal data record could not be read or saved. Please contact support." | ERROR |
| ERR-0500 | Config file error (generic) | Config JSON is missing, unreadable, or structurally invalid | "Application configuration could not be loaded. Please reinstall or reset settings." | CRITICAL |
| ERR-0501 | Required config key missing | `ConfigReader.read_config()` cannot find a mandatory key | "Configuration key '{key}' is missing. Please reset the application settings." | ERROR |
| ERR-0600 | Security / authentication error (generic) | Auth, authorisation, or integrity check fails | "Access denied. Please log in again." | CRITICAL |
| ERR-0601 | accounts.json absent | `ConfigReader.read_accounts()` cannot locate `accounts.json` | "User account data is missing. Please contact your administrator." | CRITICAL |
| ERR-0700 | Integrity error (generic) | Internal data-integrity constraint violated | "A data integrity error occurred. Please contact support." | CRITICAL |
| ERR-0701 | Duplicate audit-log entry | `AuditRepository.log_action()` detects a duplicate event_id | "An internal logging conflict was detected. No data loss occurred." | WARNING |
| ERR-0800 | Backup error (generic) | Backup creation or verification fails | "A backup could not be created. Please check available disk space." | ERROR |
| ERR-0801 | Backup directory not writable | `BackupService.create_backup()` cannot write to the backup directory | "The backup directory is not writable. Please check folder permissions." | ERROR |

---

## Notes

- Codes in ranges `ERR-0000`–`ERR-0099` are reserved for base/infrastructure.
- Codes in ranges `ERR-0100`–`ERR-0199` are for `TemplateError` subclasses.
- Codes in ranges `ERR-0200`–`ERR-0299` are for `WorkbookError` / `LockError` subclasses.
- Codes in ranges `ERR-0300`–`ERR-0399` are for `MaskEngineError` subclasses.
- Codes in ranges `ERR-0400`–`ERR-0499` are for `ValidationError` subclasses (incl. transitional helpers).
- Codes in ranges `ERR-0500`–`ERR-0599` are for `ConfigError` subclasses.
- Codes in ranges `ERR-0600`–`ERR-0699` are for `SecurityError` subclasses.
- Codes in ranges `ERR-0700`–`ERR-0799` are for `IntegrityError` subclasses.
- Codes in ranges `ERR-0800`–`ERR-0899` are for `BackupError` subclasses.
- Transitional error codes (`ERR-0410`, `ERR-0420`) will be removed in M7 when `src/database/` is migrated to `src/db/`.
- Cross-reference: `src/exceptions/exceptions.py` — `default_error_code` class attribute on each exception class.
- Cross-reference: DEV-015 (error_codes.md registry requirement).
