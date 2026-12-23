"""Scotiabank: Supplementary Regulatory Capital Disclosures Q4 2025, table CR9.

Portfolio names are split over lines, some of them on the row lines themselves
("Lending 0.15 to <0.25 ..."), so names are built from the label lines and the text
before each PD range. Retail and non-retail are separate tables with their own titles.
"""

from __future__ import annotations

from decimal import Decimal

from pillar3_pd_backtest.parsers.base import (
    YEAR_LINE_RE,
    Band,
    ParseError,
    is_dash,
    make_band,
    read_blocks,
    split_pages,
    validate_bands,
)
from pillar3_pd_backtest.sources import SOURCES

BANK = "bns"

# Counted by hand from data/interim/bns_cr9_pages.txt (PDF pages 65 and 66 for retail,
# 67 and 68 for non-retail). Seven bands in each portfolio, no total row, no default band.
EXPECTED_RETAIL_BY_PORTFOLIO: dict[tuple[int, str], int] = {
    (2025, "Retail - insured exposures secured by residential real estate"): 7,
    (2025, "Retail - uninsured exposures secured by residential real estate"): 7,
    (2025, "Retail - qualifying revolving (QRRE)"): 7,
    (2025, "Other Retail Exposures"): 7,
}
EXPECTED_RETAIL_BANDS = 28
# Sovereign, Bank, Corporate - Other, Corporate-Specialized Lending.
EXPECTED_WHOLESALE_BANDS = 28


# The first words of each portfolio name. They end the column headings above the first row.
LABEL_STARTS = ("Retail -", "Other Retail", "Sovereign", "Bank", "Corporate")


def _as_percent(token: str) -> str:
    """Column c on the retail pages of 2022 and 2023 is a share ('0.29' for 29%).

    The share has two decimals, so small PDs come out as 0.00. Column c is not tested.
    """
    if token.endswith("%") or is_dash(token):
        return token
    return f"{Decimal(token) * 100}%"


def parse(text: str, source_file: str | None = None) -> list[Band]:
    source = SOURCES[BANK]
    source_file = source_file or source.file
    rows: list[Band] = []
    year: int | None = None
    for page, lines in split_pages(text):
        title = next((ln.strip() for ln in lines if ln.startswith("CR9:")), source.table_title)
        for ln in lines:
            match = YEAR_LINE_RE.match(ln.strip())
            if match:
                year = int(match.group(1))
        if year is None:
            raise ParseError(f"bns page {page}: no 'Q4 <year>' line yet")
        segment = "wholesale" if "Non-Retail" in title else "retail"
        for name, raw_rows in read_blocks(
            lines, collect_label_lines=True, label_starts=LABEL_STARTS
        ):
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
                        c_token=_as_percent(raw.c_token),
                        d_token=raw.d_token,
                        count_tokens=raw.count_tokens,
                        i_token=raw.i_token,
                    )
                )
    return validate_bands(rows)
