"""Tests for detector module."""

from pdf2md.detector import count_cjk_chars


class TestCountCjkChars:
    def test_pure_english(self):
        assert count_cjk_chars("Hello World 123") == 0

    def test_pure_chinese(self):
        # 5 CJK chars
        assert count_cjk_chars("你好世界测试") == 6

    def test_mixed(self):
        assert count_cjk_chars("KRAS p.G12D 基因突变") == 4

    def test_empty(self):
        assert count_cjk_chars("") == 0

    def test_cjk_symbols_excluded(self):
        # ASCII punctuation shouldn't count
        assert count_cjk_chars("!@#$%^&*()") == 0

    def test_cjk_punctuation_included(self):
        # Chinese comma + period are in U+3000-303F range
        assert count_cjk_chars("，。") == 2

    def test_extension_a(self):
        # CJK Extension A range U+3400-4DBF
        assert count_cjk_chars("㐀㐁") == 2
