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
