"""Tests for CLI."""

from pathlib import Path
import pytest
from click.testing import CliRunner

from pdf2md.cli import main


class TestCliBasic:
    def test_converts_single_pdf_next_to_source(self, clean_zh_pdf: Path, tmp_path: Path):
        # Copy fixture into tmp_path so we don't pollute fixtures/
        dst_pdf = tmp_path / "input.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf)])
        assert result.exit_code == 0, result.output
        out_md = tmp_path / "input.md"
        assert out_md.exists()
        assert "基因检测报告" in out_md.read_text(encoding="utf-8")

    def test_missing_file_exit_code_2(self, tmp_path: Path):
        runner = CliRunner()
        result = runner.invoke(main, [str(tmp_path / "nope.pdf")])
        assert result.exit_code == 2

    def test_non_pdf_extension_exit_code_2(self, tmp_path: Path):
        fake = tmp_path / "notapdf.txt"
        fake.write_text("hello")
        runner = CliRunner()
        result = runner.invoke(main, [str(fake)])
        assert result.exit_code == 2


class TestCliFlags:
    def test_dry_run_does_not_write_output(self, clean_zh_pdf: Path, tmp_path: Path):
        dst_pdf = tmp_path / "input.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf), "--dry-run"])
        assert result.exit_code == 0
        assert "strategy=" in result.output
        assert not (tmp_path / "input.md").exists()

    def test_force_ocr_and_no_ocr_conflict(self, clean_zh_pdf: Path, tmp_path: Path):
        dst_pdf = tmp_path / "input.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf), "--force-ocr", "--no-ocr"])
        assert result.exit_code == 2

    def test_custom_output_path(self, clean_zh_pdf: Path, tmp_path: Path):
        dst_pdf = tmp_path / "input.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())
        custom_out = tmp_path / "custom" / "result.md"

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf), "-o", str(custom_out)])
        assert result.exit_code == 0, result.output
        assert custom_out.exists()

    def test_jsonl_log_sidecar(self, clean_zh_pdf: Path, tmp_path: Path):
        import json as _json
        dst_pdf = tmp_path / "input.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf)])
        assert result.exit_code == 0
        log = (tmp_path / "input.log").read_text(encoding="utf-8")
        entry = _json.loads(log.strip())
        assert entry["strategy_used"] == "native"
        assert "probe" in entry
        assert "warnings" in entry

    def test_single_pdf_output_into_existing_directory(
        self, clean_zh_pdf: Path, tmp_path: Path
    ):
        """Regression: -o existing_dir/ must write <stem>.md inside the dir, not crash."""
        dst_pdf = tmp_path / "report.pdf"
        dst_pdf.write_bytes(clean_zh_pdf.read_bytes())
        output_dir = tmp_path / "out"
        output_dir.mkdir()

        runner = CliRunner()
        result = runner.invoke(main, [str(dst_pdf), "-o", str(output_dir)])
        assert result.exit_code == 0, result.output

        expected_md = output_dir / "report.md"
        assert expected_md.exists(), f"Expected {expected_md} to exist"
        assert "基因检测报告" in expected_md.read_text(encoding="utf-8")
