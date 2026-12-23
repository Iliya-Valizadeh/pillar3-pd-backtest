"""TD: Supplemental Regulatory Disclosure Q4 2025, table CR9 (non-retail and retail).

Each row has a line number, and the portfolio label sits on the first row of its block.
Percent signs appear on only some numbers, so rows are read as a list of numbers: c, d,
e, f, g, h, i. The text must already be free of doubled characters (see extract.dedouble).
The non-retail PD range "10.00 to <100.00" is split over two lines.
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

BANK = "td"
_PD = r"\d+\.\d\d to <\d+\.\d\d"
ROW_RE = re.compile(rf"^(?:(?P<label>.+?)\s+)?(?P<line>\d+)\s+(?P<pd>{_PD})\s*(?P<rest>.*)$")
SPLIT_HEAD_RE = re.compile(rf"^(?P<pd>{_PD})\s+[A-Za-z].*$")
# Fiscal 2021 prints the first retail label at the start of the column headings.
HEADING_LABEL_RE = re.compile(r"^(?P<label>Canadian Retail Insured) PD range\b")
SPLIT_TAIL_RE = re.compile(r"^(?P<line>\d+) and below\s+(?P<rest>.*)$")

# Counted by hand from data/interim/td_cr9_pages.txt (PDF page 89). Seven bands in each
# portfolio and a Total row, which is not a band. The page has no "U.S. Insured" block.
EXPECTED_RETAIL_BY_PORTFOLIO: dict[tuple[int, str], int] = {
    (2025, "Canada Insured"): 7,
    (2025, "Canada Uninsured"): 7,
    (2025, "U.S. Uninsured"): 7,
    (2025, "Qualifying Revolving Retail (QRR)"): 7,
    (2025, "Other Retail"): 7,
}
EXPECTED_RETAIL_BANDS = 35
# PDF page 88: Corporate Canada, Corporate U.S., Sovereign, Bank. Seven bands each.
EXPECTED_WHOLESALE_BANDS = 28


def _clean_label(label: str) -> str:
    """Drop a footnote digit glued to the end of a label ('Canada4' -> 'Canada')."""
    return re.sub(r"(?<=[A-Za-z.)])\d+$", "", label.strip())


def parse(text: str, source_file: str | None = None) -> list[Band]:
    source = SOURCES[BANK]
    source_file = source_file or source.file
    rows: list[Band] = []
    for page, lines in split_pages(text):
        title = next((ln.strip() for ln in lines if ln.startswith("IRB")), source.table_title)
        year_match = next((m for ln in lines if (m := re.search(r"LINE (\d{4})", ln))), None)
        if year_match is None:
            raise ParseError(f"td page {page}: no 'LINE <year>' header")
        year = int(year_match.group(1))
        wholesale = "Non-Retail" in title
        segment = "wholesale" if wholesale else "retail"
        portfolio: str | None = None
        split_pd: str | None = None
        for line in lines:
            stripped = line.strip()
            pd_range: str
            rest: str
            row = ROW_RE.match(stripped)
            tail = SPLIT_TAIL_RE.match(stripped)
            heading = HEADING_LABEL_RE.match(stripped)
            if heading:
                portfolio = heading.group("label")
                continue
            if row:
                if row.group("label"):
                    portfolio = _clean_label(row.group("label"))
                    if wholesale and portfolio in {"Canada", "U.S."}:
                        portfolio = f"Corporate - {portfolio}"
                pd_range, rest = row.group("pd"), row.group("rest")
            elif SPLIT_HEAD_RE.match(stripped):
                split_pd = SPLIT_HEAD_RE.match(stripped).group("pd")  # type: ignore[union-attr]
                continue
            elif tail and split_pd:
                pd_range, rest, split_pd = split_pd, tail.group("rest"), None
            else:
                continue
            if portfolio is None:
                raise ParseError(f"td page {page}: band row before any portfolio: {line!r}")
            # "n/a" is a rating first, and after that a value that is not given.
            rest = re.sub(r"^n/a\b", "", rest).replace("n/a", "–")
            numbers = number_tokens(rest)
            if len(numbers) != 7:
                raise ParseError(f"td page {page}: expected 7 numbers in {line!r}")
            rows.append(
                make_band(
                    bank=BANK,
                    source_file=source_file,
                    pdf_page=page,
                    table_title=title,
                    year=year,
                    portfolio=portfolio,
                    segment=segment,
                    pd_range=pd_range,
                    c_token=numbers[0],
                    d_token=numbers[1],
                    count_tokens=numbers[2:6],
                    i_token=numbers[6],
                )
            )
    return validate_bands(rows)
