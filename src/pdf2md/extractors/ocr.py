"""OCR fallback via ocrmypdf + pymupdf4llm."""

from pathlib import Path
import subprocess
import tempfile

import pymupdf4llm


def extract(pdf_path: Path | str, lang: str = "chi_sim+eng") -> str:
    """Run OCR on PDF, then extract markdown from the OCR'd copy.

    Uses ocrmypdf to add a text layer via tesseract. The intermediate
    OCR'd PDF is written to a temp file and deleted after extraction.

    Raises subprocess.CalledProcessError if ocrmypdf fails. The pipeline
    layer is responsible for catching this and falling back to pdftotext.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    with tempfile.NamedTemporaryFile(
        suffix=".pdf", delete=False
    ) as tmp:
        ocr_out = Path(tmp.name)

    try:
        # --force-ocr: re-OCR even if a text layer exists (we suspect it's broken)
        # --output-type pdf: plain PDF (not PDF/A) for simpler downstream handling
        # --quiet: suppress ocrmypdf stdout; errors still surface via exit code
        subprocess.run(
            [
                "ocrmypdf",
                "--force-ocr",
                "-l", lang,
                "--output-type", "pdf",
                "--quiet",
                str(pdf_path),
                str(ocr_out),
            ],
            check=True,
        )
        return pymupdf4llm.to_markdown(str(ocr_out))
    finally:
        if ocr_out.exists():
            ocr_out.unlink()
