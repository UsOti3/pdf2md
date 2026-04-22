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


from pdf2md.postprocess import strip_page_artifacts


class TestStripPageArtifacts:
    def test_removes_page_x_of_y(self):
        md = "content\nPage 1 of 5\nmore content"
        assert strip_page_artifacts(md) == "content\nmore content"

    def test_removes_chinese_page_markers(self):
        md = "第 1 页 / 共 10 页\ncontent"
        assert strip_page_artifacts(md) == "content"

    def test_removes_isolated_page_numbers(self):
        # A line containing only a number, likely a page footer
        md = "content\n\n3\n\nnext chapter"
        assert strip_page_artifacts(md) == "content\n\nnext chapter"

    def test_keeps_numbers_in_context(self):
        md = "KRAS p.G12D detected at 15.3% VAF"
        assert strip_page_artifacts(md) == md

    def test_keeps_numbers_in_bullet_lists(self):
        md = "- 1\n- 2\n- 3"
        assert strip_page_artifacts(md) == md


from pdf2md.postprocess import clean


class TestClean:
    def test_clean_applies_all_transforms(self):
        raw = "\n\n# Title   \n\n\nPage 1 of 3\n\ncontent    \n\n\n"
        result = clean(raw)
        # Should have trimmed leading/trailing, removed page marker,
        # collapsed multiple blanks, stripped trailing spaces
        assert "Page 1 of 3" not in result
        assert not result.startswith("\n")
        assert not result.endswith("\n")
        assert "   \n" not in result  # no trailing-space lines
        assert result.startswith("# Title")
        assert "content" in result
