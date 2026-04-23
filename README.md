# pdf2md

Convert any PDF into LLM-ready markdown, with Chinese-preserving OCR fallback.

Built for medical reports, corporate policies, market research, financial statements — anything you want a language model to read.

## Quick start

```bash
pdf2md report.pdf
# → report.md + report.log in the same directory
```

## What it does

1. **Probes** the PDF's text layer in under 1 second
2. **Native path** (fast, ~2s/page): uses `pymupdf4llm` when text layer is clean
3. **OCR path** (robust, ~30-60s/page): falls back to `ocrmypdf` + Tesseract when:
   - PDF is a scan (no text layer)
   - Chinese fonts have broken Unicode mappings (common in medical PDFs)
   - Page is image-heavy

## Installation

### Windows (one-time setup)

```powershell
# From C:\workspace\pdf2md\
.\scripts\install.ps1
```

Installs:
- Python dependencies into `.venv/`
- Tesseract OCR 5.x + `chi_sim` language pack
- Ghostscript 10.x (required by ocrmypdf)

### Manual Python install

```bash
python -m venv .venv
.venv/Scripts/pip install -e .
```

You still need Tesseract and Ghostscript on your PATH. See `scripts/install.ps1` for details.

## Usage

### Single file

```bash
pdf2md report.pdf
pdf2md report.pdf -o out/result.md
```

### Batch

```bash
pdf2md *.pdf                   # shell glob, one .md per input
pdf2md *.pdf -o output_dir/    # all markdowns go to output_dir/
```

### Tuning

| Flag | What it does |
|---|---|
| `--force-ocr` | Skip detection, always OCR. Slower but safer. |
| `--no-ocr` | Forbid OCR. Fails loudly if detector wanted it. |
| `--lang chi_sim+eng` | Override OCR language. Auto-chosen otherwise. |
| `--dry-run` | Only probe; print strategy choice without extracting. |
| `-v` / `--verbose` | Print probe reasoning. |
| `-q` / `--quiet` | Errors only. |

### Exit codes

- `0` — success
- `1` — conversion failed (OCR crashed etc.)
- `2` — bad arguments (file not found, not a PDF)
- `3` — PDF encrypted

## Output

Each PDF produces two files:
- `<name>.md` — the markdown
- `<name>.log` — a JSONL entry recording strategy, timing, probe metrics, warnings

Example log entry:
```json
{"source_pdf": "report.pdf", "output_md": "report.md", "strategy_used": "ocr",
 "elapsed_seconds": 42.3, "probe": {"strategy": "ocr", "reason": "low CJK ratio (1.2%...)"},
 "warnings": []}
```

## How the detector decides

Scans the first 3 pages, then:

| Condition | Decision |
|---|---|
| `< 50 chars/page` | OCR (scanned) |
| `CJK ratio < 5%` and document has some CJK | OCR (broken font) |
| `image coverage > 80%` | OCR (image-only) |
| else | Native |

Override with `--force-ocr` or `--no-ocr`.

## Development

```bash
.venv/Scripts/pip install -e ".[dev]"
.venv/Scripts/pytest
```

Test fixtures are generated on first run inside `tests/fixtures/`. Don't commit real user PDFs.

## License

MIT.
