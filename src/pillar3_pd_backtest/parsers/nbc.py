"""National Bank of Canada: Supplementary Regulatory Capital and Pillar 3 Disclosure Q4 2025.

One file holds two years: Q4 2025 (PDF pages 41 to 43) and Q4 2024 (pages 44 to 46).
The minus sign prints as U+2212. The portfolio name sits on the first two rows of each
block ("Residential Mortgages" then "– insured").
"""

from __future__ import annotations

import re

from pillar3_pd_backtest.parsers.base import (
    Band,
    ParseError,
    make_band,
    read_blocks,
    split_pages,
    validate_bands,
)
from pillar3_pd_backtest.sources import SOURCES

BANK = "nbc"

# Counted by hand from data/interim/nbc_cr9_pages.txt. Seven bands in each portfolio and
# year (the bands end at 10.00 to <100.00, there is no default band). Retail is on PDF
# page 41 (Q4 2025) and 44 (Q4 2024).
_RETAIL = (
    "Residential Mortgages – insured",
    "Residential Mortgages and HELOCs – uninsured",
    "Qualifying revolving retail",
    "Other retail",
)
RETAIL_STARTS = ("Residential", "Qualifying revolving", "Other retail")
EXPECTED_RETAIL_BY_PORTFOLIO: dict[tuple[int, str], int] = {
    (year, name): 7 for year in (2025, 2024) for name in _RETAIL
}
EXPECTED_RETAIL_BANDS = 56
# Q4 2025: Corporate, Sovereign (AIRB), Corporate, Financial institutions (FIRB).
# Q4 2024: the same four. Seven bands each.
EXPECTED_WHOLESALE_BANDS = 56


def parse(text: str, source_file: str | None = None) -> list[Band]:
    source = SOURCES[BANK]
    source_file = source_file or source.file
    rows: list[Band] = []
    for page, lines in split_pages(text):
        title = next((ln.strip() for ln in lines if ln.startswith("CR9")), source.table_title)
        year_match = next(
            (m for ln in lines if (m := re.fullmatch(r"Q4 (\d{4})", ln.strip()))), None
        )
        if year_match is None:
            raise ParseError(f"nbc page {page}: no 'Q4 <year>' line")
        year = int(year_match.group(1))
        for name, raw_rows in read_blocks(lines, collect_label_lines=False):
            # The Q4 2024 retail page prints "individual borrowers" in its footnote, so
            # the segment is read from the portfolio name, not from the footnote.
            segment = "retail" if name.startswith(RETAIL_STARTS) else "wholesale"
            for raw in raw_rows:
                rows.append(
                    make_band(
                        bank=BANK,
                        source_file=source_file,
                        pdf_page=page,
                        table_title=title,
                        year=year,
                        portfolio=name,
                        segment=segment,
                        pd_range=raw.pd_range,
                        c_token=raw.c_token,
                        d_token=raw.d_token,
                        count_tokens=raw.count_tokens,
                        i_token=raw.i_token,
                    )
                )
    return validate_bands(rows)
