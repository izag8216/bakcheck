#!/usr/bin/env python3
"""Example: basic backup verification."""

from pathlib import Path
from bakcheck.scanner import compare_directories
from bakcheck.report import format_report

# Create test directories (in real use, point to actual dirs)
src = Path("my-project")
bak = Path("backup/my-project")

result = compare_directories(src, bak)

# Print report
print(format_report(result))

# Check programmatically
if result.has_issues():
    print(f"\nFound {len(result.issues)} issues!")
    for issue in result.missing_in_backup():
        print(f"  Missing: {issue.path}")
else:
    print("\nBackup is intact!")
