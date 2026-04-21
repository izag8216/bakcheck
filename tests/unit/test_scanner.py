"""Unit tests for bakcheck.scanner."""

import hashlib
from pathlib import Path

from bakcheck.scanner import ScanResult, compare_directories, _sha256


class TestSha256:
    def test_returns_hex_string(self, tmp_path: Path):
        f = tmp_path / "test.txt"
        f.write_text("hello world")
        result = _sha256(f)
        expected = hashlib.sha256(b"hello world").hexdigest()
        assert result == expected
        assert len(result) == 64

    def test_empty_file(self, tmp_path: Path):
        f = tmp_path / "empty.txt"
        f.write_bytes(b"")
        result = _sha256(f)
        expected = hashlib.sha256(b"").hexdigest()
        assert result == expected


class TestCompareIdentical:
    def test_identical_dirs_no_issues(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("aaa")
        (bak / "a.txt").write_text("aaa")
        (src / "b.txt").write_text("bbb")
        (bak / "b.txt").write_text("bbb")

        result = compare_directories(src, bak)
        assert result.source_files == 2
        assert result.backup_files == 2
        assert not result.has_issues()

    def test_identical_sizes(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        content = "x" * 100
        (src / "file.dat").write_text(content)
        (bak / "file.dat").write_text(content)

        result = compare_directories(src, bak)
        assert result.source_size == result.backup_size


class TestMissingFiles:
    def test_missing_in_backup(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "present.txt").write_text("yes")
        (src / "missing.txt").write_text("no")
        (bak / "present.txt").write_text("yes")

        result = compare_directories(src, bak)
        assert result.has_issues()
        missing = result.missing_in_backup()
        assert len(missing) == 1
        assert missing[0].path == "missing.txt"

    def test_missing_in_source(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")
        (bak / "extra.txt").write_text("extra")

        result = compare_directories(src, bak)
        extra = result.missing_in_source()
        assert len(extra) == 1
        assert extra[0].path == "extra.txt"


class TestSizeDrift:
    def test_size_drift_detected(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "file.txt").write_text("short")
        (bak / "file.txt").write_text("much longer content here")

        result = compare_directories(src, bak)
        drifts = result.size_drifts()
        assert len(drifts) == 1
        assert drifts[0].path == "file.txt"


class TestSpotCheck:
    def test_spot_check_pass(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        for i in range(20):
            content = f"content-{i}"
            (src / f"f{i}.txt").write_text(content)
            (bak / f"f{i}.txt").write_text(content)

        result = compare_directories(src, bak, hash_mode="spot", spot_count=5)
        assert result.spot_checked == 5
        assert result.spot_mismatches == 0
        assert not result.has_issues()

    def test_spot_check_detects_mismatch(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "good.txt").write_text("same")
        (bak / "good.txt").write_text("same")
        (src / "bad.txt").write_text("original")
        (bak / "bad.txt").write_text("corrupted")

        result = compare_directories(src, bak, hash_mode="full")
        assert result.has_issues()
        hashes = result.hash_mismatches()
        assert len(hashes) == 1
        assert hashes[0].path == "bad.txt"


class TestFullHash:
    def test_full_hash_pass(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        content = "identical binary content"
        (src / "bin.dat").write_bytes(content.encode())
        (bak / "bin.dat").write_bytes(content.encode())

        result = compare_directories(src, bak, hash_mode="full")
        assert not result.has_issues()
        assert result.spot_checked == 1


class TestEmptyDirs:
    def test_both_empty(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()

        result = compare_directories(src, bak)
        assert result.source_files == 0
        assert result.backup_files == 0
        assert not result.has_issues()


class TestSubdirectories:
    def test_nested_files(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        (src / "sub").mkdir(parents=True)
        (bak / "sub").mkdir(parents=True)
        (src / "sub" / "deep.txt").write_text("deep")
        (bak / "sub" / "deep.txt").write_text("deep")

        result = compare_directories(src, bak)
        assert result.source_files == 1
        assert not result.has_issues()

    def test_nested_missing(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        (src / "sub").mkdir(parents=True)
        bak.mkdir()
        (src / "sub" / "deep.txt").write_text("deep")

        result = compare_directories(src, bak)
        assert result.has_issues()
        missing = result.missing_in_backup()
        assert len(missing) == 1
        assert "deep.txt" in missing[0].path
