"""Unit tests for bakcheck.report."""

import json
from pathlib import Path

from bakcheck.report import format_report, format_text, format_json
from bakcheck.scanner import ScanResult, FileIssue, compare_directories


class TestTextReport:
    def test_pass_report(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        result = compare_directories(src, bak)
        report = format_text(result)
        assert "PASS" in report
        assert "No integrity issues" in report

    def test_fail_report(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (src / "b.txt").write_text("b")
        (bak / "a.txt").write_text("a")

        result = compare_directories(src, bak)
        report = format_text(result)
        assert "FAIL" in report
        assert "Missing in backup" in report
        assert "b.txt" in report

    def test_size_drift_report(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "f.txt").write_text("short")
        (bak / "f.txt").write_text("very long content")

        result = compare_directories(src, bak)
        report = format_text(result)
        assert "Size drift" in report


class TestJsonReport:
    def test_json_pass(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        result = compare_directories(src, bak)
        report = format_json(result)
        data = json.loads(report)
        assert data["pass"] is True
        assert data["issue_count"] == 0
        assert data["issues"] == []

    def test_json_fail(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("different")

        result = compare_directories(src, bak)
        report = format_json(result)
        data = json.loads(report)
        assert data["pass"] is False
        assert data["issue_count"] > 0
        assert any(i["issue"] == "size_drift" for i in data["issues"])

    def test_json_has_source_backup(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()

        result = compare_directories(src, bak)
        report = format_json(result)
        data = json.loads(report)
        assert str(src) in data["source"]
        assert str(bak) in data["backup"]


class TestFormatReportDispatch:
    def test_text_default(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        result = compare_directories(src, bak)
        report = format_report(result, fmt="text")
        assert "bakcheck" in report

    def test_json_format(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        result = compare_directories(src, bak)
        report = format_report(result, fmt="json")
        data = json.loads(report)
        assert "pass" in data
