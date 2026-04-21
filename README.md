<p align="center">
  <img src="assets/banner.svg" alt="bakcheck" width="820">
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <img src="https://img.shields.io/badge/Tests-28%20passing-22C55E?style=for-the-badge" alt="Tests">
  <img src="https://img.shields.io/badge/License-MIT-3B82F6?style=for-the-badge" alt="License">
</p>

**bakcheck** is a CLI tool that verifies backup integrity by comparing source and backup directories. It detects missing files, size drift, extra files, and (optionally) SHA256 hash mismatches -- without re-copying anything.

## Features

- Compare directories by file count, total size, and SHA256 hash
- Spot-check mode: randomly sample N files for hash verification (fast)
- Full hash mode: verify every file (thorough, slower)
- CI-friendly: exit code 0 = pass, 1 = issues found
- JSON output for automation
- Zero dependencies beyond Python stdlib

## Installation

```bash
pip install bakcheck
```

## Quick Start

```bash
# Basic comparison (file count + sizes)
bakcheck verify ./my-project/ ./backup/my-project/

# Spot-check 50 files with SHA256
bakcheck verify --spot-check 50 ./my-project/ ./backup/my-project/

# Full hash verification of all files
bakcheck verify --full-hash ./my-project/ ./backup/my-project/

# JSON report for CI pipelines
bakcheck verify --format json ./src/ ./backup/ > report.json

# Save report to file
bakcheck verify --output report.txt ./src/ ./backup/
```

## Output Example

```
============================================================
  bakcheck -- Backup Integrity Report
============================================================

  Source: /home/user/my-project
  Backup: /mnt/backup/my-project

------------------------------------------------------------
  Source files:         142  (23.4 MB)
  Backup files:         140  (23.1 MB)
------------------------------------------------------------
  Spot-checked:          50  files (SHA256)

  FAIL -- 3 issue(s) found:

  Missing in backup (2):
    - docs/roadmap.md
    - src/utils.py

  Size drift (1):
    ~ data/config.json

============================================================
```

## CLI Reference

| Command | Description |
|---------|-------------|
| `bakcheck verify <src> <bak>` | Compare source and backup directories |
| `bakcheck version` | Show version |

### Verify Options

| Option | Description |
|--------|-------------|
| `--spot-check N` | Randomly sample N files for SHA256 |
| `--full-hash` | Hash all files (slow for large dirs) |
| `--format text\|json` | Output format (default: text) |
| `--output FILE` | Write report to file |

## Use Cases

- Verify nightly backup jobs completed correctly
- Pre-restore validation: check backup is intact before restoring
- CI/CD: fail pipeline if backup drift detected
- NAS/cloud sync verification
- Migration sanity check (before/after moving data)

## Development

```bash
git clone https://github.com/izag8216/bakcheck.git
cd bakcheck
pip install -e ".[dev]"
pytest
```

## License

MIT
