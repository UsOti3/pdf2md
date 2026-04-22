"""Probe PDF text-layer quality and pick extraction strategy."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import pymupdf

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


# Strategy thresholds (spec §2). Pure English text is fine; we only trigger OCR
# when we suspect the text layer itself is broken or missing.
_MIN_CHARS_PER_PAGE = 50         # Below this = likely scanned
_MAX_IMAGE_COVERAGE = 0.8        # Above this = page is mostly image
_CJK_BROKEN_THRESHOLD = 0.05     # Below this CJK ratio AND we saw some Chinese = broken CMap
_MIN_CJK_TO_ASSUME_CHINESE = 20  # Below this total CJK = treat as non-Chinese doc


@dataclass
class ProbeResult:
    """Outcome of detector.probe()."""
    strategy: Literal["native", "ocr"]
    reason: str
    metrics: dict = field(default_factory=dict)


def decide_strategy(
    total_chars: int,
    cjk_chars: int,
    pages: int,
    image_coverage: float,
) -> ProbeResult:
    """Pick extraction strategy based on probe metrics."""
    metrics = {
        "total_chars": total_chars,
        "cjk_chars": cjk_chars,
        "pages": pages,
        "image_coverage": image_coverage,
    }

    # Rule 1: Too little text → must be scanned
    chars_per_page = total_chars / pages if pages else 0
    if chars_per_page < _MIN_CHARS_PER_PAGE:
        return ProbeResult(
            strategy="ocr",
            reason=f"low text density ({chars_per_page:.1f} chars/page, likely scanned)",
            metrics=metrics,
        )

    # Rule 2: Lots of text but CJK ratio is suspiciously low → broken Chinese font
    # Only triggers if document seems to be a Chinese document (has SOME CJK characters,
    # suggesting the content was meant to be Chinese but extraction lost most of it).
    if total_chars > 0:
        cjk_ratio = cjk_chars / total_chars
        if (
            cjk_chars >= _MIN_CJK_TO_ASSUME_CHINESE
            and cjk_ratio < _CJK_BROKEN_THRESHOLD
        ):
            return ProbeResult(
                strategy="ocr",
                reason=f"low CJK ratio ({cjk_ratio:.2%}, suspected broken Chinese CMap)",
                metrics=metrics,
            )

    # Rule 3: Image-heavy page
    if image_coverage > _MAX_IMAGE_COVERAGE:
        return ProbeResult(
            strategy="ocr",
            reason=f"high image coverage ({image_coverage:.0%})",
            metrics=metrics,
        )

    # Default: native extraction
    return ProbeResult(
        strategy="native",
        reason="text layer looks clean",
        metrics=metrics,
    )


_PROBE_MAX_PAGES = 3  # Only scan the first N pages for speed


def probe(pdf_path: Path | str) -> ProbeResult:
    """Open PDF, measure text-layer quality on first pages, decide strategy."""
    pdf_path = Path(pdf_path)
    doc = pymupdf.open(pdf_path)
    try:
        pages = doc.page_count
        probe_pages = min(pages, _PROBE_MAX_PAGES)

        total_chars = 0
        cjk_chars = 0
        image_area = 0.0
        page_area = 0.0

        for i in range(probe_pages):
            page = doc[i]
            text = page.get_text()
            total_chars += len(text)
            cjk_chars += count_cjk_chars(text)

            rect = page.rect
            page_area += rect.width * rect.height

            for img in page.get_images(full=True):
                # get_image_bbox(img[7]) returns bbox tuple
                try:
                    bbox = page.get_image_bbox(img)
                    image_area += (bbox.x1 - bbox.x0) * (bbox.y1 - bbox.y0)
                except Exception:
                    # Fall back: assume average image size of 20% of page
                    image_area += 0.2 * rect.width * rect.height

        image_coverage = image_area / page_area if page_area else 0.0
        # Clamp to [0, 1] in case images overlap
        image_coverage = min(image_coverage, 1.0)

        return decide_strategy(
            total_chars=total_chars,
            cjk_chars=cjk_chars,
            pages=probe_pages,
            image_coverage=image_coverage,
        )
    finally:
        doc.close()
