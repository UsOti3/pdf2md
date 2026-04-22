"""Tests for pipeline module."""

import pytest
from pdf2md.pipeline import convert, ConvertResult


class TestConvert:
    def test_returns_convert_result(self, clean_zh_pdf):
        result = convert(clean_zh_pdf)
        assert isinstance(result, ConvertResult)

    def test_clean_pdf_uses_native_strategy(self, clean_zh_pdf):
        result = convert(clean_zh_pdf)
        assert result.strategy_used == "native"

    def test_markdown_contains_content(self, clean_zh_pdf):
        result = convert(clean_zh_pdf)
        assert "基因检测报告" in result.markdown
        assert "KRAS" in result.markdown

    def test_result_has_probe_and_elapsed(self, clean_zh_pdf):
        result = convert(clean_zh_pdf)
        assert result.probe is not None
        assert result.elapsed_seconds >= 0
        assert isinstance(result.warnings, list)

    def test_force_ocr_override(self, clean_zh_pdf):
        """--force-ocr should bypass detector."""
        # Skip if OCR tools aren't installed
        import shutil
        if not (shutil.which("ocrmypdf") and shutil.which("tesseract")):
            pytest.skip("OCR tools not installed")
        result = convert(clean_zh_pdf, force_ocr=True)
        assert result.strategy_used == "ocr"

    def test_no_ocr_override_on_clean_pdf(self, clean_zh_pdf):
        """--no-ocr should force native even if detector wanted OCR."""
        result = convert(clean_zh_pdf, no_ocr=True)
        assert result.strategy_used == "native"

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            convert(tmp_path / "nope.pdf")
