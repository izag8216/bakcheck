"""Unit tests for bakcheck.cli."""

import json
from pathlib import Path

from bakcheck.cli import main


class TestVersion:
    def test_version_command(self, capsys):
        rc = main(["version"])
        assert rc == 0
        captured = capsys.readouterr()
        assert "bakcheck" in captured.out
        assert "0.1.0" in captured.out


class TestVerify:
    def test_identical_dirs_pass(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        bak = tmpbak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        rc = main(["verify", str(src), str(bak)])
        assert rc == 0
        captured = capsys.readouterr()
        assert "PASS" in captured.out

    def test_missing_file_fail(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "present.txt").write_text("yes")
        (src / "absent.txt").write_text("no")
        (bak / "present.txt").write_text("yes")

        rc = main(["verify", str(src), str(bak)])
        assert rc == 1
        captured = capsys.readouterr()
        assert "FAIL" in captured.out

    def test_json_output(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        rc = main(["verify", str(src), str(bak), "--format", "json"])
        assert rc == 0
        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["pass"] is True

    def test_output_to_file(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        out = tmp_path / "report.txt"
        src.mkdir()
        bak.mkdir()
        (src / "a.txt").write_text("a")
        (bak / "a.txt").write_text("a")

        rc = main(["verify", str(src), str(bak), "--output", str(out)])
        assert rc == 0
        assert out.exists()
        content = out.read_text()
        assert "PASS" in content

    def test_source_not_found(self, tmp_path: Path, capsys):
        bak = tmp_path / "bak"
        bak.mkdir()
        rc = main(["verify", str(tmp_path / "nonexistent"), str(bak)])
        assert rc == 1

    def test_backup_not_found(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        src.mkdir()
        rc = main(["verify", str(src), str(tmp_path / "nonexistent")])
        assert rc == 1

    def test_spot_check_flag(self, tmp_path: Path, capsys):
        src = tmp_path / "src"
        bak = tmp_path / "bak"
        src.mkdir()
        bak.mkdir()
        for i in range(10):
            (src / f"f{i}.txt").write_text(f"content-{i}")
            (bak / f"f{i}.txt").write_text(f"content-{i}")

        rc = main(["verify", str(src), str(bak), "--spot-check", "5"])
        assert rc == 0
        captured = capsys.readouterr()
        assert "Spot-checked" in captured.out


class TestNoCommand:
    def test_no_args_shows_help(self, capsys):
        rc = main([])
        assert rc == 0
