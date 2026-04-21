# API Reference

## `bakcheck.scanner`

### `compare_directories(source, backup, hash_mode, spot_count)`

Compare two directories for integrity.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `source` | `Path` | required | Source directory |
| `backup` | `Path` | required | Backup directory |
| `hash_mode` | `str` | `"none"` | `"none"`, `"spot"`, or `"full"` |
| `spot_count` | `int \| None` | `None` | Files to spot-check (hash_mode="spot") |

**Returns:** `ScanResult`

### `ScanResult`

| Field | Type | Description |
|-------|------|-------------|
| `source` | `Path` | Source directory path |
| `backup` | `Path` | Backup directory path |
| `source_files` | `int` | File count in source |
| `backup_files` | `int` | File count in backup |
| `source_size` | `int` | Total bytes in source |
| `backup_size` | `int` | Total bytes in backup |
| `issues` | `list[FileIssue]` | List of detected issues |
| `spot_checked` | `int` | Number of files hash-checked |
| `spot_mismatches` | `int` | Hash mismatches in spot-check |

### `FileIssue`

| Field | Type | Description |
|-------|------|-------------|
| `path` | `str` | Relative file path |
| `issue` | `str` | Issue type: `missing_in_backup`, `missing_in_source`, `size_drift`, `hash_mismatch` |

## `bakcheck.report`

### `format_report(result, fmt)`

Format a ScanResult as text or JSON.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `result` | `ScanResult` | required | Scan result |
| `fmt` | `str` | `"text"` | `"text"` or `"json"` |

**Returns:** `str`

## `bakcheck.cli`

### `main(argv)`

Entry point for CLI execution.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `argv` | `list[str] \| None` | `None` | Command-line arguments |

**Returns:** `int` (0=success, 1=issues found)
