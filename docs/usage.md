# Usage Guide

## Basic Verification

Compare two directories by file count and size:

```bash
bakcheck verify ./source/ ./backup/
```

This reports:
- Missing files (in source but not in backup)
- Extra files (in backup but not in source)
- Size drift (files present in both but different sizes)

## Hash Verification

### Spot-Check Mode

Randomly sample N files and verify their SHA256 hashes:

```bash
bakcheck verify --spot-check 50 ./source/ ./backup/
```

Fast and statistically meaningful for large directories.

### Full Hash Mode

Hash every file in both directories:

```bash
bakcheck verify --full-hash ./source/ ./backup/
```

Slow for large directories but provides complete integrity verification.

## Output Formats

### Text (default)

Human-readable report with PASS/FAIL status.

### JSON

Machine-readable output for CI/CD pipelines:

```bash
bakcheck verify --format json ./source/ ./backup/
```

Fields: `pass`, `issue_count`, `issues[]`, `source_files`, `backup_files`, etc.

### File Output

Save report to a file:

```bash
bakcheck verify --output nightly-report.txt ./source/ ./backup/
```

## CI/CD Integration

bakcheck exits with code 0 on pass, 1 on issues. Perfect for CI:

```yaml
- name: Verify backup
  run: bakcheck verify ./src/ ./backup/ --format json --output report.json
```

## Common Patterns

### Nightly backup verification

```bash
bakcheck verify --spot-check 100 /data/project/ /backup/project/
```

### Pre-restore validation

```bash
bakcheck verify --full-hash /backup/project/ /restore/project/
```

### NAS sync check

```bash
bakcheck verify --format json /local/docs/ /nas/docs/ > sync-report.json
```
