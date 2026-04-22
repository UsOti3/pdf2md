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


from pdf2md.detector import decide_strategy, ProbeResult


class TestDecideStrategy:
    def test_scanned_triggers_ocr(self):
        # Very low char density = likely scanned
        result = decide_strategy(total_chars=100, cjk_chars=50, pages=5, image_coverage=0.1)
        assert result.strategy == "ocr"
        assert "scanned" in result.reason.lower() or "low text" in result.reason.lower()

    def test_broken_cmap_triggers_ocr(self):
        # Document has lots of Chinese CJK but extraction recovered almost none
        # Simulating: CMap broken, only some chars recovered
        result = decide_strategy(total_chars=5000, cjk_chars=50, pages=10, image_coverage=0.2)
        assert result.strategy == "ocr"
        assert "cjk" in result.reason.lower() or "cmap" in result.reason.lower()

    def test_image_heavy_triggers_ocr(self):
        result = decide_strategy(total_chars=2000, cjk_chars=500, pages=5, image_coverage=0.9)
        assert result.strategy == "ocr"
        assert "image" in result.reason.lower()

    def test_clean_chinese_uses_native(self):
        # Plenty of CJK chars relative to total
        result = decide_strategy(total_chars=5000, cjk_chars=3000, pages=10, image_coverage=0.1)
        assert result.strategy == "native"

    def test_pure_english_uses_native(self):
        # No CJK at all is fine if text density is high
        result = decide_strategy(total_chars=5000, cjk_chars=0, pages=10, image_coverage=0.1)
        assert result.strategy == "native"

    def test_result_is_dataclass(self):
        result = decide_strategy(total_chars=5000, cjk_chars=3000, pages=10, image_coverage=0.1)
        assert isinstance(result, ProbeResult)
        assert result.metrics["total_chars"] == 5000
        assert result.metrics["cjk_chars"] == 3000
        assert result.metrics["pages"] == 10
        assert result.metrics["image_coverage"] == 0.1


from pdf2md.detector import probe


class TestProbe:
    def test_probe_clean_chinese_pdf(self, clean_zh_pdf):
        result = probe(clean_zh_pdf)
        assert result.strategy == "native"
        assert result.metrics["cjk_chars"] > 0
        assert result.metrics["pages"] == 1
        assert result.metrics["total_chars"] > 0
