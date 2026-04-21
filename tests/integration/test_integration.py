"""Integration tests for bakcheck end-to-end workflow."""

import json
import subprocess
import sys
from pathlib import Path


def _run_bakcheck(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "bakcheck.cli", *args],
        capture_output=True,
        text=True,
    )


class TestE2EVerify:
    def test_clean_backup_passes(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "doc.txt").write_text("important data")
        (bak / "doc.txt").write_text("important data")
        (src / "img.png").write_bytes(b"\x89PNG\r\n")
        (bak / "img.png").write_bytes(b"\x89PNG\r\n")

        p = _run_bakcheck("verify", str(src), str(bak))
        assert p.returncode == 0
        assert "PASS" in p.stdout

    def test_corrupted_backup_fails(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "data.bin").write_bytes(b"\x00\x01\x02\x03")
        (bak / "data.bin").write_bytes(b"\x00\x01\x02\xFF")

        p = _run_bakcheck("verify", str(src), str(bak), "--full-hash")
        assert p.returncode == 1

    def test_json_output_file(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        out = tmp_path / "report.json"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        p = _run_bakcheck("verify", str(src), str(bak), "--format", "json", "--output", str(out))
        assert p.returncode == 0
        data = json.loads(out.read_text())
        assert data["pass"] is True

    def test_missing_files_detected(self, tmp_path: Path):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (src / "b.txt").write_text("b")
        (src / "c.txt").write_text("c")
        (bak / "a.txt").write_text("a")
        (bak / "c.txt").write_text("c")

        p = _run_bakcheck("verify", str(src), str(bak))
        assert p.returncode == 1
        assert "b.txt" in p.stdout
