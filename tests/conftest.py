"""Shared test fixtures."""

from pathlib import Path
import pymupdf
import pytest


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def clean_zh_pdf(fixtures_dir: Path) -> Path:
    """A PDF with clean Chinese text layer (no font issues)."""
    fixtures_dir.mkdir(exist_ok=True)
    pdf_path = fixtures_dir / "clean_zh.pdf"

    if pdf_path.exists():
        return pdf_path

    doc = pymupdf.open()
    page = doc.new_page()
    # Use a CJK-capable font built into PyMuPDF
    page.insert_text(
        (50, 100),
        "基因检测报告\n姓名：张三\n性别：男\n日期：2026-04-22\n结论：阳性\n备注：需复查",
        fontname="china-s",  # PyMuPDF built-in simplified Chinese font
        fontsize=12,
    )
    page.insert_text(
        (50, 250),
        "KRAS p.G12D detected. TP53 wild-type. EGFR negative.",
        fontsize=12,
    )
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture(scope="session")
def scanned_zh_pdf(fixtures_dir: Path, clean_zh_pdf: Path) -> Path:
    """A PDF with no text layer (rendered as image only) — forces OCR path."""
    fixtures_dir.mkdir(exist_ok=True)
    pdf_path = fixtures_dir / "scanned_zh.pdf"

    if pdf_path.exists():
        return pdf_path

    # Render the clean PDF to an image, then embed in a fresh PDF with no text layer
    src = pymupdf.open(clean_zh_pdf)
    dst = pymupdf.open()
    for page in src:
        pix = page.get_pixmap(dpi=200)
        new_page = dst.new_page(width=page.rect.width, height=page.rect.height)
        new_page.insert_image(new_page.rect, stream=pix.tobytes("png"))
    dst.save(str(pdf_path))
    src.close()
    dst.close()
    return pdf_path
