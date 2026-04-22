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
