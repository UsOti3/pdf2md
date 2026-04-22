"""Tests for extractors (native and OCR)."""

import pytest
from pdf2md.extractors.native import extract as native_extract


class TestNativeExtract:
    def test_extracts_chinese_from_clean_pdf(self, clean_zh_pdf):
        md = native_extract(clean_zh_pdf)
        assert isinstance(md, str)
        assert "基因检测报告" in md

    def test_extracts_english_from_clean_pdf(self, clean_zh_pdf):
        md = native_extract(clean_zh_pdf)
        assert "KRAS" in md

    def test_returns_markdown(self, clean_zh_pdf):
        md = native_extract(clean_zh_pdf)
        # pymupdf4llm output should be non-empty string
        assert len(md) > 0

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises((FileNotFoundError, RuntimeError)):
            native_extract(tmp_path / "does_not_exist.pdf")
