"""CIBC: Pillar 3 Report and Supplementary Regulatory Capital Disclosure, Oct 31, 2025.

CIBC uses its own PD bands (and the last one is "Over 11%"). Numbers have no percent
signs. A dash in c, d or i means "not given" (None). A dash in a count means zero.
Total rows have no label and no PD range, so they are not bands. Some print with split
numbers such as "7 .73" (handled by base.join_split_numbers).
"""

from __future__ import annotations

import re

from pillar3_pd_backtest.parsers.base import (
    Band,
    ParseError,
    make_band,
    number_tokens,
    split_pages,
    validate_bands,
)
from pillar3_pd_backtest.sources import SOURCES

BANK = "cibc"
ROW_RE = re.compile(
    r"^(?P<pd>\d+\.\d\d to <\d+\.\d\d|Over \d+%)\s+(?P<rating>[A-Z]+)\s+(?P<rest>.*)$"
)

# Counted by hand from data/interim/cibc_cr9_pages.txt (PDF page 59). Seven bands in each
# retail portfolio (six bands plus "Over 11%"), and one unlabelled total row each.
EXPECTED_RETAIL_BY_PORTFOLIO: dict[tuple[int, str], int] = {
    (2025, "Real estate secured personal lending"): 7,
    (2025, "Qualifying revolving retail"): 7,
    (2025, "Other retail"): 7,
    (2025, "SME retail"): 7,
}
EXPECTED_RETAIL_BANDS = 28
# PDF page 58: Corporate, Corporate specialized lending, Sovereign, Banks. Seven bands each.
EXPECTED_WHOLESALE_BANDS = 28


def parse(text: str, source_file: str | None = None) -> list[Band]:
    source = SOURCES[BANK]
    source_file = source_file or source.file
    rows: list[Band] = []
    for page, lines in split_pages(text):
        title = next((ln.strip() for ln in lines if ln.startswith("CR9")), source.table_title)
        year_match = next((m for ln in lines if (m := re.search(r"Q4/(\d\d)\b", ln))), None)
        if year_match is None:
            raise ParseError(f"cibc page {page}: no 'Q4/<yy>' header")
        year = 2000 + int(year_match.group(1))
        segment: str | None = None
        portfolio: str | None = None
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("Business and government portfolios"):
                segment, portfolio = "wholesale", None
                continue
            if stripped.startswith("Retail portfolios"):
                segment, portfolio = "retail", None
                continue
            if segment is None:
                continue
            if re.match(r"^\(\d+\)", stripped):
                break
            row = ROW_RE.match(stripped)
            if row is None:
                # A label line starts with a letter. Total rows start with a digit.
                if stripped and stripped[0].isalpha() and not stripped.startswith("October"):
                    portfolio = stripped
                continue
            if portfolio is None:
                raise ParseError(f"cibc page {page}: band row before any portfolio: {line!r}")
            numbers = number_tokens(row.group("rest"))
            if len(numbers) != 7:
                raise ParseError(f"cibc page {page}: expected 7 numbers in {line!r}")
            rows.append(
                make_band(
                    bank=BANK,
                    source_file=source_file,
                    pdf_page=page,
                    table_title=title,
                    year=year,
                    portfolio=portfolio,
                    segment=segment,
                    pd_range=row.group("pd"),
                    c_token=numbers[0],
                    d_token=numbers[1],
                    count_tokens=numbers[2:6],
                    i_token=numbers[6],
                )
            )
    return validate_bands(rows)
