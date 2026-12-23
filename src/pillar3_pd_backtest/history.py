"""Fiscal 2021 to 2024: where each table CR9 is, and `reports/history_bands.csv`.

Follows docs/decisions/0003-use-five-years-of-tables.md. Each year comes from that year's
own report. National Bank prints the year before in the same file. Those copies are used
only to count differences, so they are left out of the band table. Fiscal 2025 stays in
`reports/bands.csv`.

Run with `python -m pillar3_pd_backtest.history` or `make history`.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
from pathlib import Path

from pillar3_pd_backtest.extract import DOUBLED_BANKS, extract_pages
from pillar3_pd_backtest.parsers import PARSERS, Band
from pillar3_pd_backtest.sources import INTERIM_DIR, RAW_DIR, REPORTS_DIR, sha256_of

_RBC = "https://www.rbc.com/investor-relations/_assets-custom/pdf/"
_TD = "https://www.td.com/content/dam/tdcom/canada/about-td/pdf/quarterly-results/"
_BNS = "https://www.scotiabank.com/content/dam/scotiabank/corporate/quarterly-reports/"
_CIBC = (
    "https://www.cibc.com/content/dam/cibc-public-assets/about-cibc/investor-relations/"
    "pdfs/quarterly-results/"
)
_CIBC_2021 = (
    "https://www.cibc.com/content/dam/about_cibc/investor_relations/pdfs/quarterly_results/"
)
_NBC = (
    "https://www.nbc.ca/content/dam/bnc/a-propos-de-nous/relations-investisseurs/"
    "resultats-trimestriels/"
)


@dataclasses.dataclass(frozen=True)
class YearSource:
    bank: str
    year: int
    file: str
    url: str
    cr9_pages: tuple[int, ...]


def _s(bank: str, year: int, kind: str, url: str, *pages: int) -> YearSource:
    return YearSource(bank, year, f"{bank}_{year}q4_{kind}.pdf", url, pages)


HISTORY: tuple[YearSource, ...] = (
    _s("rbc", 2021, "pillar3", _RBC + "2021q4pillar3.pdf", 55, 56, 57),
    _s("rbc", 2022, "pillar3", _RBC + "2022q4pillar3.pdf", 55, 56, 57),
    _s("rbc", 2023, "pillar3", _RBC + "2023q4pillar3.pdf", 67, 68, 69, 70, 71),
    _s("rbc", 2024, "pillar3", _RBC + "2024q4pillar3.pdf", 68, 69, 70, 71, 72),
    _s(
        "td",
        2021,
        "supp_reg",
        _TD + "2021/2021-Q4_Supplemental_Regulatory_Disclosure_F_EN.pdf",
        67,
        68,
    ),
    _s(
        "td",
        2022,
        "supp_reg",
        _TD + "2022/2022-Q4_Supplemental_Regulatory_Disclosure_F_EN.pdf",
        67,
        68,
    ),
    _s("td", 2023, "supp_reg", _TD + "2023/q4/2023-q4-supp-reg-en.pdf", 83, 84),
    _s("td", 2024, "supp_reg", _TD + "2024/q4/2024-q4-supp-regulatory-disclosure-en.pdf", 88, 89),
    _s(
        "bns",
        2021,
        "suppreg",
        _BNS + "2021/q4/Q421-Supplementary-Regulatory-Capital-Disclosures.pdf",
        51,
        52,
        53,
        54,
    ),
    _s(
        "bns",
        2022,
        "suppreg",
        _BNS + "2022/q4/Q422-Supplementary_Regulatory_Capital_Disclosures.pdf",
        51,
        52,
        53,
        54,
    ),
    _s(
        "bns",
        2023,
        "suppreg",
        _BNS + "2023/q4/Q423_Supplementary_Regulatory_Capital_Disclosures-EN.pdf",
        65,
        66,
        67,
        68,
    ),
    _s(
        "bns",
        2024,
        "suppreg",
        _BNS + "2024/q4/Q424_Supplementary_Regulatory_Capital_Disclosures-EN.pdf",
        67,
        68,
        69,
        70,
    ),
    _s("cibc", 2021, "disclosure", _CIBC_2021 + "2021/q421disclosure-en.pdf", 39, 40),
    _s("cibc", 2022, "disclosure", _CIBC + "2022/q422disclosure-en.pdf", 39, 40),
    _s("cibc", 2023, "disclosure", _CIBC + "2023/q423disclosure-en.pdf", 50, 51),
    _s("cibc", 2024, "disclosure", _CIBC + "2024/q424disclosure-en.pdf", 57, 58),
    _s("nbc", 2021, "regcap", _NBC + "2021/suppack-regulatory-capital-q4-2021.pdf", 31, 32, 33, 34),
    _s("nbc", 2022, "regcap", _NBC + "2022/suppack-regulatory-capital-q4-2022.pdf", 31, 32, 33, 34),
    _s(
        "nbc",
        2023,
        "regcap",
        _NBC + "2023/suppack-regulatory-capital-q4-2023.pdf",
        *(42, 43, 44, 45, 46),
    ),
    _s(
        "nbc",
        2024,
        "regcap",
        _NBC + "2024/suppack-regulatory-capital-q4-2024.pdf",
        *(41, 42, 43, 44, 45, 46),
    ),
)

# (retail bands, business bands) of each report's own year, counted by hand on the PDF
# pages. Every portfolio has seven bands in every year, without totals and default rows.
EXPECTED_BANDS: dict[tuple[str, int], tuple[int, int]] = {
    ("rbc", 2021): (28, 21),
    ("rbc", 2022): (28, 21),
    ("rbc", 2023): (49, 35),
    ("rbc", 2024): (49, 35),
    ("td", 2021): (35, 28),
    ("td", 2022): (35, 28),
    ("td", 2023): (35, 28),
    ("td", 2024): (35, 28),
    ("bns", 2021): (28, 28),
    ("bns", 2022): (28, 28),
    ("bns", 2023): (28, 28),
    ("bns", 2024): (28, 28),
    ("cibc", 2021): (21, 21),
    ("cibc", 2022): (21, 21),
    ("cibc", 2023): (28, 21),
    ("cibc", 2024): (28, 28),
    ("nbc", 2021): (28, 21),
    ("nbc", 2022): (28, 21),
    ("nbc", 2023): (28, 28),
    ("nbc", 2024): (28, 28),
}


def interim_path(source: YearSource, interim_dir: Path = INTERIM_DIR) -> Path:
    return interim_dir / f"{source.bank}_{source.year}_cr9_pages.txt"


def read_source(
    source: YearSource,
    *,
    raw_dir: Path = RAW_DIR,
    interim_dir: Path = INTERIM_DIR,
    refresh: bool = False,
) -> list[Band]:
    """Every parsed row of one report, the comparison year of National Bank included."""
    path = interim_path(source, interim_dir)
    if refresh or not path.exists():
        text = extract_pages(
            raw_dir / source.file, source.cr9_pages, doubled=source.bank in DOUBLED_BANKS
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return PARSERS[source.bank](path.read_text(encoding="utf-8"), source.file)


def printed_values(b: Band) -> tuple[float, ...]:
    """The seven printed numbers of a row, with a dash read as zero."""
    rates = (b.c_weighted_pd, b.d_arith_pd, b.i_hist_default_rate)
    counts = (b.e_obligors_start, b.f_obligors_end, b.g_defaulted, b.h_new_defaulted)
    return tuple(float(r or 0) for r in rates) + tuple(float(c) for c in counts)


def count_repeats(own: list[Band], again: list[Band]) -> dict[str, int]:
    """National Bank prints a year again one report later. Count the rows that changed."""
    pairs = list(zip(own, again, strict=True))
    if any((a.year, a.portfolio, a.pd_low) != (b.year, b.portfolio, b.pd_low) for a, b in pairs):
        raise ValueError("the two copies do not list the same bands")
    return {
        "rows_printed_twice": len(pairs),
        "rows_that_differ": sum(printed_values(a) != printed_values(b) for a, b in pairs),
    }


def build(
    *,
    refresh: bool = False,
    raw_dir: Path = RAW_DIR,
    interim_dir: Path = INTERIM_DIR,
    reports_dir: Path = REPORTS_DIR,
) -> list[Band]:
    """Parse and check the 20 reports, then write the band table and the source record."""
    parsed = [
        (s, read_source(s, raw_dir=raw_dir, interim_dir=interim_dir, refresh=refresh))
        for s in HISTORY
    ]
    rows = [b for source, bands in parsed for b in bands if b.year == source.year]
    ours = {(s.bank, s.year) for s in HISTORY}
    again = [
        b
        for source, bands in parsed
        for b in bands
        if b.year != source.year and (b.bank, b.year) in ours
    ]
    copied = {(b.bank, b.year) for b in again}
    own = [b for b in rows if (b.bank, b.year) in copied]
    columns = [f.name for f in dataclasses.fields(Band)]
    with (reports_dir / "history_bands.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(dataclasses.asdict(b) for b in rows)
    record = {
        "reports": [
            {
                **dataclasses.asdict(s),
                "cr9_pages": list(s.cr9_pages),
                "sha256": sha256_of(raw_dir / s.file) if (raw_dir / s.file).exists() else None,
            }
            for s in HISTORY
        ],
        "bands": len(rows),
        "retail_bands": sum(b.segment == "retail" for b in rows),
        "national_bank_repeats": count_repeats(own, again),
    }
    text = json.dumps(record, indent=2) + "\n"
    (reports_dir / "history_sources.json").write_text(text, encoding="utf-8", newline="\n")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true", help="read the PDFs again")
    rows = build(refresh=ap.parse_args().refresh)
    print(f"wrote reports/history_bands.csv ({len(rows)} rows) and reports/history_sources.json")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
