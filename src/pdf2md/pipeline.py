"""Orchestrator: detect → extract → postprocess."""

from dataclasses import dataclass, field
from pathlib import Path
import subprocess
import time

from pdf2md.detector import probe, ProbeResult
from pdf2md.extractors import native, ocr
from pdf2md import postprocess


@dataclass
class ConvertResult:
    """Outcome of pipeline.convert()."""
    markdown: str
    strategy_used: str                       # "native" or "ocr" or "pdftotext-fallback"
    elapsed_seconds: float
    probe: ProbeResult
    warnings: list[str] = field(default_factory=list)


def convert(
    pdf_path: Path | str,
    *,
    force_ocr: bool = False,
    no_ocr: bool = False,
    lang: str | None = None,
) -> ConvertResult:
    """Full pipeline: probe → extract → postprocess.

    Args:
        pdf_path: path to input PDF
        force_ocr: skip detection, always OCR
        no_ocr: forbid OCR, use native even if detector wants OCR
        lang: override OCR language (default: chi_sim+eng if CJK found, else eng)

    Raises:
        FileNotFoundError: if pdf_path does not exist
        ValueError: if both force_ocr and no_ocr are True
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if force_ocr and no_ocr:
        raise ValueError("Cannot set both force_ocr and no_ocr")

    start = time.time()
    warnings: list[str] = []

    # Step 1: probe
    probe_result = probe(pdf_path)

    # Step 2: apply overrides
    if force_ocr:
        strategy = "ocr"
    elif no_ocr:
        strategy = "native"
        if probe_result.strategy == "ocr":
            warnings.append(
                f"Detector wanted OCR ({probe_result.reason}) but --no-ocr was set; "
                "output may have lost Chinese characters."
            )
    else:
        strategy = probe_result.strategy

    # Step 3: pick OCR language
    if lang is None:
        if probe_result.metrics.get("cjk_chars", 0) > 0:
            lang = "chi_sim+eng"
        else:
            lang = "eng"

    # Step 4: extract
    strategy_used = strategy
    if strategy == "native":
        md = native.extract(pdf_path)
    else:
        try:
            md = ocr.extract(pdf_path, lang=lang)
        except subprocess.CalledProcessError as e:
            warnings.append(
                f"ocrmypdf failed (exit {e.returncode}); falling back to pdftotext."
            )
            md = _pdftotext_fallback(pdf_path)
            strategy_used = "pdftotext-fallback"
        except FileNotFoundError as e:
            # ocrmypdf binary not on PATH
            warnings.append(
                f"ocrmypdf not found ({e}); falling back to pdftotext. "
                "Install tesseract + ghostscript via scripts/install.ps1."
            )
            md = _pdftotext_fallback(pdf_path)
            strategy_used = "pdftotext-fallback"

    # Step 5: postprocess
    md = postprocess.clean(md)

    return ConvertResult(
        markdown=md,
        strategy_used=strategy_used,
        elapsed_seconds=time.time() - start,
        probe=probe_result,
        warnings=warnings,
    )


def _pdftotext_fallback(pdf_path: Path) -> str:
    """Last-resort: use pdftotext (poppler) to extract plain text.

    This loses Chinese on broken-CMap PDFs but is better than nothing when
    OCR is unavailable. Output gets a warning banner prepended by the caller.
    """
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(pdf_path), "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        banner = "> ⚠️ OCR unavailable, used pdftotext fallback. Chinese may be incomplete.\n\n"
        return banner + result.stdout
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        return f"> ⚠️ Extraction failed entirely: {e}\n"
