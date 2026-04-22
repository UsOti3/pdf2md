"""Clean up extracted markdown: whitespace, tables, headers."""

import re


def normalize_whitespace(text: str) -> str:
    """Collapse excess blank lines, strip trailing spaces, trim edges.

    Preserves markdown table formatting (spaces inside `|...|` cells).
    """
    # Strip trailing whitespace per line, but keep internal spacing for tables
    lines = [line.rstrip() for line in text.split("\n")]
    # Collapse 3+ blank lines into one blank line
    result = "\n".join(lines)
    result = re.sub(r"\n{3,}", "\n\n", result)
    # Trim leading/trailing whitespace from the whole doc
    return result.strip()


# Page marker patterns: "Page N of M", "第 N 页", "- N -", bare "N" alone on line
_PAGE_MARKER_PATTERNS = [
    re.compile(r"^\s*Page\s+\d+\s+of\s+\d+\s*$", re.IGNORECASE),
    re.compile(r"^\s*第\s*\d+\s*页\s*/?\s*共?\s*\d*\s*页?\s*$"),
    re.compile(r"^\s*-\s*\d+\s*-\s*$"),
]
# A line containing only a number (possibly surrounded by whitespace) AND is
# surrounded by blank lines → likely a page number footer
_LONE_NUMBER = re.compile(r"^\s*\d+\s*$")


def strip_page_artifacts(text: str) -> str:
    """Remove page headers/footers that survived extraction."""
    lines = text.split("\n")
    kept: list[str] = []

    for i, line in enumerate(lines):
        # Explicit page markers — always drop
        if any(p.match(line) for p in _PAGE_MARKER_PATTERNS):
            continue

        # Lone number, surrounded by blank lines → page number
        if _LONE_NUMBER.match(line):
            prev_blank = i == 0 or not lines[i - 1].strip()
            next_blank = i == len(lines) - 1 or not lines[i + 1].strip()
            if prev_blank and next_blank:
                continue

        kept.append(line)

    # Collapse any double-blank runs introduced by dropped lines
    result = "\n".join(kept)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result


def clean(text: str) -> str:
    """Apply all postprocessing transforms in order."""
    text = strip_page_artifacts(text)
    text = normalize_whitespace(text)
    return text
