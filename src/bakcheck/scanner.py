"""Directory comparison and hash verification engine."""

from __future__ import annotations

import hashlib
import os
import random
from dataclasses import dataclass, field
from pathlib import Path


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _scan_files(directory: Path) -> dict[str, int]:
    """Return {relative_path: size} for all files under directory."""
    files: dict[str, int] = {}
    for root, _, filenames in os.walk(directory):
        for name in filenames:
            full = Path(root) / name
            rel = str(full.relative_to(directory))
            try:
                files[rel] = full.stat().st_size
            except OSError:
                continue
    return files


@dataclass
class FileIssue:
    path: str
    issue: str  # "missing_in_backup" | "missing_in_source" | "size_drift" | "hash_mismatch"


@dataclass
class ScanResult:
    source: Path
    backup: Path
    source_files: int = 0
    backup_files: int = 0
    source_size: int = 0
    backup_size: int = 0
    issues: list[FileIssue] = field(default_factory=list)
    spot_checked: int = 0
    spot_mismatches: int = 0

    def has_issues(self) -> bool:
        return len(self.issues) > 0

    def missing_in_backup(self) -> list[FileIssue]:
        return [i for i in self.issues if i.issue == "missing_in_backup"]

    def missing_in_source(self) -> list[FileIssue]:
        return [i for i in self.issues if i.issue == "missing_in_source"]

    def size_drifts(self) -> list[FileIssue]:
        return [i for i in self.issues if i.issue == "size_drift"]

    def hash_mismatches(self) -> list[FileIssue]:
        return [i for i in self.issues if i.issue == "hash_mismatch"]


def compare_directories(
    source: Path,
    backup: Path,
    hash_mode: str = "none",
    spot_count: int | None = None,
) -> ScanResult:
    """Compare source and backup directories for integrity.

    Args:
        source: Source directory path.
        backup: Backup directory path.
        hash_mode: "none" (size only), "spot" (sample N files), "full" (all files).
        spot_count: Number of files to spot-check (only when hash_mode="spot").
    """
    result = ScanResult(source=source, backup=backup)

    src_files = _scan_files(source)
    bak_files = _scan_files(backup)

    result.source_files = len(src_files)
    result.backup_files = len(bak_files)
    result.source_size = sum(src_files.values())
    result.backup_size = sum(bak_files.values())

    src_set = set(src_files.keys())
    bak_set = set(bak_files.keys())

    for path in sorted(src_set - bak_set):
        result.issues.append(FileIssue(path=path, issue="missing_in_backup"))

    for path in sorted(bak_set - src_set):
        result.issues.append(FileIssue(path=path, issue="missing_in_source"))

    common = src_set & bak_set
    for path in sorted(common):
        if src_files[path] != bak_files[path]:
            result.issues.append(FileIssue(path=path, issue="size_drift"))

    if hash_mode == "full":
        for path in sorted(common):
            src_hash = _sha256(source / path)
            bak_hash = _sha256(backup / path)
            if src_hash != bak_hash:
                result.issues.append(FileIssue(path=path, issue="hash_mismatch"))
        result.spot_checked = len(common)
    elif hash_mode == "spot" and common:
        sample_size = min(spot_count or 10, len(common))
        sample = random.sample(sorted(common), sample_size)
        for path in sample:
            src_hash = _sha256(source / path)
            bak_hash = _sha256(backup / path)
            if src_hash != bak_hash:
                result.issues.append(FileIssue(path=path, issue="hash_mismatch"))
                result.spot_mismatches += 1
        result.spot_checked = len(sample)

    return result
