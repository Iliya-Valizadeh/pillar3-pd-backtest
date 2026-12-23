"""RBC: Pillar 3 Report Q4 2025, table CR9 (A-IRB and F-IRB).

The column headers come out garbled in the text, so rows are read by structure: a PD
range, rating text, then c and d (both with a percent sign), then e to h and i.
Portfolio headings are matched against a fixed list.
"""

from __future__ import annotations

import re

from pillar3_pd_backtest.parsers.base import (
    Band,
    ParseError,
    make_band,
    read_pct_row,
    split_pages,
    validate_bands,
)
from pillar3_pd_backtest.sources import SOURCES

BANK = "rbc"
# (pattern for the heading line, portfolio name, segment, is_aggregate)
HEADINGS: list[tuple[str, str, str, bool]] = [
    (r"^\d+ Sovereigns$", "Sovereigns", "wholesale", False),
    (r"^\d+ Banks$", "Banks", "wholesale", False),
    (r"^\d+ Corporates$", "Corporates", "wholesale", False),
    (r"^Corporates - Specialised$", "Corporates - Specialised Lending", "wholesale", False),
    (r"^\d+ Retail residential mortgages$", "Retail residential mortgages", "retail", True),
    (
        r"^Of which: Retail - Insured",
        "Retail - Insured exposure secured by real estate",
        "retail",
        False,
    ),
    (
        r"^Of which: Retail - Uninsured",
        "Retail - Uninsured residential mortgages",
        "retail",
        False,
    ),
    # Fiscal 2021 and 2022: one mortgage portfolio without HELOCs, and no insured split.
    (
        r"^Retail residential mortgages excl\.$",
        "Retail residential mortgages excl. HELOCs",
        "retail",
        False,
    ),
    (r"^(?:\d+c Of which:|\d+) HELOCs$", "HELOCs", "retail", False),
    (r"^\d+ Qualifying revolving retail\d?$", "Qualifying revolving retail", "retail", False),
    (r"^\d+ Retail – SME$", "Retail – SME", "retail", False),
    (r"^\d+ Other retail$", "Other retail", "retail", False),
]

# Counted by hand from the PDF page text (data/interim/rbc_cr9_pages.txt), not from the
# parser. Seven bands in each retail portfolio (the 100% default band is dropped).
# "Retail residential mortgages" is the sum of insured, uninsured and HELOCs.
EXPECTED_RETAIL_BY_PORTFOLIO: dict[tuple[int, str], int] = {
    (2025, "Retail residential mortgages"): 7,
    (2025, "Retail - Insured exposure secured by real estate"): 7,
    (2025, "Retail - Uninsured residential mortgages"): 7,
    (2025, "HELOCs"): 7,
    (2025, "Qualifying revolving retail"): 7,
    (2025, "Retail – SME"): 7,
    (2025, "Other retail"): 7,
}
EXPECTED_RETAIL_BANDS = 49
# Sovereigns, Corporates, Corporates - Specialised Lending (A-IRB), Banks, Corporates (F-IRB).
EXPECTED_WHOLESALE_BANDS = 35


def parse(text: str, source_file: str | None = None) -> list[Band]:
    source = SOURCES[BANK]
    source_file = source_file or source.file
    rows: list[Band] = []
    for page, lines in split_pages(text):
        title = next((ln for ln in lines if ln.startswith("CR9:")), source.table_title)
        year_match = next(
            (m for ln in lines if (m := re.search(r"As at October 31, (\d{4})", ln))), None
        )
        if year_match is None:
            raise ParseError(f"rbc page {page}: no 'As at October 31, <year>' line")
        year = int(year_match.group(1))
        current: tuple[str, str, bool] | None = None
        for line in lines:
            stripped = line.strip()
            for pattern, name, segment, aggregate in HEADINGS:
                if re.match(pattern, stripped):
                    current = (name, segment, aggregate)
                    break
            raw = read_pct_row(line)
            if raw is None:
                continue
            if current is None:
                raise ParseError(f"rbc page {page}: band row before any portfolio: {line!r}")
            rows.append(
                make_band(
                    bank=BANK,
                    source_file=source_file,
                    pdf_page=page,
                    table_title=title,
                    year=year,
                    portfolio=current[0],
                    segment=current[1],
                    pd_range=raw.pd_range,
                    c_token=raw.c_token,
                    d_token=raw.d_token,
                    count_tokens=raw.count_tokens,
                    i_token=raw.i_token,
                    is_aggregate=current[2],
                )
            )
    return validate_bands(rows)
