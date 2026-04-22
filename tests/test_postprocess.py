"""Tests for postprocess module."""

from pdf2md.postprocess import normalize_whitespace


class TestNormalizeWhitespace:
    def test_collapses_triple_newlines(self):
        assert normalize_whitespace("a\n\n\n\nb") == "a\n\nb"

    def test_strips_trailing_whitespace_per_line(self):
        assert normalize_whitespace("hello   \nworld  ") == "hello\nworld"

    def test_preserves_single_newlines(self):
        assert normalize_whitespace("a\nb\nc") == "a\nb\nc"

    def test_strips_leading_and_trailing_blank_lines(self):
        assert normalize_whitespace("\n\n  hello\n\n  ") == "hello"

    def test_preserves_markdown_table_spacing(self):
        md = "| col1 | col2 |\n|------|------|\n| a    | b    |"
        assert normalize_whitespace(md) == md
