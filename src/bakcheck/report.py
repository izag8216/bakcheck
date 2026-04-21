"""Report formatting for scan results."""

from __future__ import annotations

import json
from pathlib import Path

from bakcheck.scanner import ScanResult


def _human_size(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size) < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024  # type: ignore[assignment]
    return f"{size:.1f} PB"


def format_text(result: ScanResult) -> str:
    lines: list[str] = []
    lines.append("=" * 60)
    lines.append("  bakcheck -- Backup Integrity Report")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"  Source: {result.source}")
    lines.append(f"  Backup: {result.backup}")
    lines.append("")
    lines.append("-" * 60)
    lines.append(f"  Source files:  {result.source_files:>10}  ({_human_size(result.source_size)})")
    lines.append(f"  Backup files:  {result.backup_files:>10}  ({_human_size(result.backup_size)})")
    lines.append("-" * 60)

    if result.spot_checked > 0:
        lines.append(f"  Spot-checked:  {result.spot_checked:>10}  files (SHA256)")
        if result.spot_mismatches > 0:
            lines.append(f"  Hash fails:    {result.spot_mismatches:>10}  MISMATCHES")
    lines.append("")

    if not result.has_issues():
        lines.append("  PASS -- No integrity issues found.")
        lines.append("=" * 60)
        return "\n".join(lines)

    missing_bak = result.missing_in_backup()
    missing_src = result.missing_in_source()
    drifts = result.size_drifts()
    hashes = result.hash_mismatches()

    lines.append(f"  FAIL -- {len(result.issues)} issue(s) found:")
    lines.append("")

    if missing_bak:
        lines.append(f"  Missing in backup ({len(missing_bak)}):")
        for issue in missing_bak:
            lines.append(f"    - {issue.path}")
        lines.append("")

    if missing_src:
        lines.append(f"  Extra in backup / missing in source ({len(missing_src)}):")
        for issue in missing_src:
            lines.append(f"    + {issue.path}")
        lines.append("")

    if drifts:
        lines.append(f"  Size drift ({len(drifts)}):")
        for issue in drifts:
            lines.append(f"    ~ {issue.path}")
        lines.append("")

    if hashes:
        lines.append(f"  Hash mismatch ({len(hashes)}):")
        for issue in hashes:
            lines.append(f"    # {issue.path}")
        lines.append("")

    lines.append("=" * 60)
    return "\n".join(lines)


def format_json(result: ScanResult) -> str:
    data = {
        "source": str(result.source),
        "backup": str(result.backup),
        "source_files": result.source_files,
        "backup_files": result.backup_files,
        "source_size": result.source_size,
        "backup_size": result.backup_size,
        "spot_checked": result.spot_checked,
        "spot_mismatches": result.spot_mismatches,
        "pass": not result.has_issues(),
        "issue_count": len(result.issues),
        "issues": [
            {"path": i.path, "issue": i.issue}
            for i in result.issues
        ],
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def format_report(result: ScanResult, fmt: str = "text") -> str:
    if fmt == "json":
        return format_json(result)
    return format_text(result)
