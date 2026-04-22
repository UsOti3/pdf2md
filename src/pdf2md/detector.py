"""Probe PDF text-layer quality and pick extraction strategy."""

# CJK Unicode ranges we consider "Chinese text":
# U+3000-303F  CJK Symbols and Punctuation
# U+3400-4DBF  CJK Unified Ideographs Extension A
# U+4E00-9FFF  CJK Unified Ideographs (main block)
# U+FF00-FFEF  Halfwidth and Fullwidth Forms (e.g. fullwidth comma U+FF0C)
_CJK_RANGES = [
    (0x3000, 0x303F),
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xFF00, 0xFFEF),
]


def count_cjk_chars(text: str) -> int:
    """Count characters in CJK ranges."""
    count = 0
    for ch in text:
        cp = ord(ch)
        for lo, hi in _CJK_RANGES:
            if lo <= cp <= hi:
                count += 1
                break
    return count
