"""Native extraction via pymupdf4llm."""

from pathlib import Path
import pymupdf4llm


def extract(pdf_path: Path | str) -> str:
    """Extract markdown from PDF using pymupdf4llm.

    Relies on the PDF having a valid text layer. For broken/missing text layers,
    use extractors.ocr.extract instead (pipeline routes automatically).
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    return pymupdf4llm.to_markdown(str(pdf_path))
