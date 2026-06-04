"""Command-line interface for pdf2md."""

from pathlib import Path
import json
import sys

import click

from pdf2md.pipeline import convert


# Exit codes (spec §5)
EXIT_OK = 0
EXIT_CONVERT_FAIL = 1
EXIT_BAD_ARGS = 2
EXIT_ENCRYPTED = 3


@click.command()
@click.argument("pdfs", nargs=-1, required=True, type=click.Path())
@click.option("-o", "--output", "output_path",
              type=click.Path(), default=None,
              help="Output path (file for single PDF, directory for multiple). "
                   "Default: same directory as input, same stem with .md extension.")
@click.option("--force-ocr", is_flag=True, default=False,
              help="Skip detection, always OCR.")
@click.option("--no-ocr", is_flag=True, default=False,
              help="Forbid OCR, use native extraction even if detector wants OCR.")
@click.option("--lang", default=None,
              help="OCR language (default: auto chi_sim+eng or eng).")
@click.option("--dry-run", is_flag=True, default=False,
              help="Only probe; report strategy choice without extracting.")
@click.option("-v", "--verbose", is_flag=True, default=False)
@click.option("-q", "--quiet", is_flag=True, default=False)
def main(pdfs, output_path, force_ocr, no_ocr, lang, dry_run, verbose, quiet):
    """Convert PDF(s) to markdown. Default output: <input>.md next to source."""
    if force_ocr and no_ocr:
        click.echo("Error: --force-ocr and --no-ocr are mutually exclusive", err=True)
        sys.exit(EXIT_BAD_ARGS)

    pdf_paths = [Path(p) for p in pdfs]

    # Validate all inputs upfront
    for p in pdf_paths:
        if not p.exists():
            click.echo(f"Error: file not found: {p}", err=True)
            sys.exit(EXIT_BAD_ARGS)
        if p.suffix.lower() != ".pdf":
            click.echo(f"Error: not a PDF (extension): {p}", err=True)
            sys.exit(EXIT_BAD_ARGS)

    # Resolve output paths
    if output_path is not None and len(pdf_paths) > 1:
        out_dir = Path(output_path)
        out_dir.mkdir(parents=True, exist_ok=True)
    else:
        out_dir = None

    exit_code = EXIT_OK

    for pdf in pdf_paths:
        try:
            _process_one(
                pdf=pdf,
                output_path=output_path,
                out_dir=out_dir,
                multiple=len(pdf_paths) > 1,
                force_ocr=force_ocr,
                no_ocr=no_ocr,
                lang=lang,
                dry_run=dry_run,
                verbose=verbose,
                quiet=quiet,
            )
        except FileNotFoundError as e:
            click.echo(f"Error: {e}", err=True)
            exit_code = max(exit_code, EXIT_CONVERT_FAIL)
        except Exception as e:
            click.echo(f"Error converting {pdf}: {e}", err=True)
            exit_code = max(exit_code, EXIT_CONVERT_FAIL)

    sys.exit(exit_code)


def _process_one(pdf, output_path, out_dir, multiple, force_ocr, no_ocr,
                 lang, dry_run, verbose, quiet):
    if dry_run:
        from pdf2md.detector import probe
        result = probe(pdf)
        click.echo(f"{pdf}: strategy={result.strategy} reason={result.reason}")
        return

    result = convert(
        pdf,
        force_ocr=force_ocr,
        no_ocr=no_ocr,
        lang=lang,
    )

    # Determine output path
    if output_path is None:
        md_path = pdf.with_suffix(".md")
    elif multiple:
        md_path = out_dir / (pdf.stem + ".md")
    else:
        out = Path(output_path)
        if out.is_dir() or str(output_path).endswith(("/", "\\")):
            md_path = out / (pdf.stem + ".md")
        else:
            md_path = out

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(result.markdown, encoding="utf-8")

    # Sidecar log (JSONL)
    log_path = md_path.with_suffix(".log")
    log_entry = {
        "source_pdf": str(pdf),
        "output_md": str(md_path),
        "strategy_used": result.strategy_used,
        "elapsed_seconds": round(result.elapsed_seconds, 2),
        "probe": {
            "strategy": result.probe.strategy,
            "reason": result.probe.reason,
            "metrics": result.probe.metrics,
        },
        "warnings": result.warnings,
    }
    log_path.write_text(json.dumps(log_entry, ensure_ascii=False) + "\n",
                        encoding="utf-8")

    if not quiet:
        click.echo(
            f"{pdf} → {md_path} "
            f"[{result.strategy_used}, {result.elapsed_seconds:.1f}s]"
        )
        for w in result.warnings:
            click.echo(f"  ⚠️ {w}", err=True)
        if verbose:
            click.echo(f"  probe: {result.probe.reason}")
