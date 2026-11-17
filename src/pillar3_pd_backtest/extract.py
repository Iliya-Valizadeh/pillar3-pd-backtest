"""Pull the CR9 pages out of a bank's PDF and save their text in `data/interim/`.

Memory on the working PC is tight, so this opens one PDF, reads one page at a time, and
drops each page's cache before the next. The output has one `=== PDF page N ===` header
per page, the same as the files the parsers read.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

import pdfplumber

from pillar3_pd_backtest.sources import INTERIM_DIR, RAW_DIR, SOURCES

# Banks whose PDF prints every character twice.
DOUBLED_BANKS = frozenset({"td"})


def _is_doubled(token: str) -> bool:
    return len(token) % 2 == 0 and all(token[i] == token[i + 1] for i in range(0, len(token), 2))


def dedouble(line: str) -> str:
    """Undo a line in which every character is printed twice ('IIRRBB' -> 'IRB').

    TD's PDF doubles each character but not the gaps between words, so the line is read
    word by word. The line is changed only if it has at least one letter and every
    space-separated word has an even length with the characters at positions 0, 2, 4 ...
    equal to the ones at 1, 3, 5 ... A real "88" is safe, because "Page 88" has a word
    ("Page") that is not doubled, so the whole line is left alone. A line made only of
    ambiguous words such as "AA 88" cannot be told apart and is treated as doubled.
    """
    words = line.split()
    if not words or not any(ch.isalpha() for ch in line):
        return line
    if not all(_is_doubled(word) for word in words):
        return line
    return re.sub(r"\S+", lambda m: m.group(0)[::2], line)


def dedouble_text(text: str) -> str:
    return "\n".join(dedouble(line) for line in text.split("\n"))


def extract_pages(pdf_path: Path, pages: Iterable[int], *, doubled: bool = False) -> str:
    """Text of the given 1-based pages, one page at a time, with page headers."""
    parts: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for number in pages:
            page = pdf.pages[number - 1]
            text = page.extract_text() or ""
            page.flush_cache()
            if doubled:
                text = dedouble_text(text)
            parts.append(f"\n=== PDF page {number} ===\n{text}\n")
    return "".join(parts)


def interim_path(bank: str, interim_dir: Path = INTERIM_DIR) -> Path:
    return interim_dir / f"{bank}_cr9_pages.txt"


def extract_bank(
    bank: str,
    *,
    raw_dir: Path = RAW_DIR,
    interim_dir: Path = INTERIM_DIR,
    refresh: bool = False,
) -> Path:
    """Write `<bank>_cr9_pages.txt` unless it exists (or `refresh`). Returns the path."""
    out = interim_path(bank, interim_dir)
    if out.exists() and not refresh:
        return out
    source = SOURCES[bank]
    pdf_path = raw_dir / source.file
    if not pdf_path.exists():
        raise FileNotFoundError(f"{pdf_path} is missing and {out} does not exist")
    text = extract_pages(pdf_path, source.cr9_pages, doubled=bank in DOUBLED_BANKS)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return out
