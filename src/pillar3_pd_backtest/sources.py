"""Where each bank's CR9 table comes from, and a hash of each raw PDF.

Every value is taken from `FEASIBILITY.md` or from the page text in
`data/interim/`. Page numbers are 1-based PDF pages.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RAW_DIR = REPO / "data" / "raw"
INTERIM_DIR = REPO / "data" / "interim"
REPORTS_DIR = REPO / "reports"


@dataclass(frozen=True)
class Source:
    bank: str
    file: str
    url: str
    cr9_pages: tuple[int, ...]
    table_title: str
    obligor_unit: str
    obligor_unit_quote: str
    pd_band_scheme: str


SOURCES: dict[str, Source] = {
    "rbc": Source(
        bank="rbc",
        file="rbc_2025q4_pillar3.pdf",
        url="https://www.rbc.com/investor-relations/_assets-custom/pdf/2025q4pillar3.pdf",
        cr9_pages=(69, 70, 71, 72, 73),
        table_title="CR9: A-IRB – Credit risk exposures by portfolio and PD range",
        obligor_unit="borrowers in each PD band (a retail borrower can repeat across bands)",
        obligor_unit_quote=(
            "Number of obligors is defined as the number of borrowers in each PD band. "
            "For Retail exposures, a borrower can appear in multiple PD bands if the "
            "borrower has more than one type of product with the bank."
        ),
        pd_band_scheme="BCBS prescribed",
    ),
    "td": Source(
        bank="td",
        file="td_2025q4_supp_reg.pdf",
        url=(
            "https://www.td.com/content/dam/tdcom/canada/about-td/pdf/quarterly-results/"
            "2025/q4/q4-2025-supplemental-regulatory-disclosure-en.pdf"
        ),
        cr9_pages=(88, 89),
        table_title=(
            "IRB – Backtesting of Probability of Default (PD) per Portfolio – Retail (CR9)"
        ),
        obligor_unit="not stated for retail",
        obligor_unit_quote=(
            "(none: the footnotes define retail default only, as "
            "delinquency of 90 days or more for most retail products)"
        ),
        pd_band_scheme="BCBS prescribed",
    ),
    "bns": Source(
        bank="bns",
        file="bns_2025q4_suppreg.pdf",
        url=(
            "https://www.scotiabank.com/content/dam/scotiabank/corporate/quarterly-reports/"
            "2025/q4/Q425_Supplementary_Regulatory_Capital_Disclosures-EN.pdf"
        ),
        cr9_pages=(65, 66, 67, 68),
        table_title=(
            "CR9: IRB – Backtesting of probability of default (PD) per portfolio - Retail(1)"
        ),
        obligor_unit="accounts",
        obligor_unit_quote="Number of obligors is based on the number of accounts.",
        pd_band_scheme="BCBS prescribed",
    ),
    "cibc": Source(
        bank="cibc",
        file="cibc_2025q4_disclosure.pdf",
        url=(
            "https://www.cibc.com/content/dam/cibc-public-assets/about-cibc/"
            "investor-relations/pdfs/quarterly-results/2025/q425disclosure-en.pdf"
        ),
        cr9_pages=(58, 59),
        table_title="CR9: IRB - BACK-TESTING OF PD PER PORTFOLIO (1)",
        obligor_unit="accounts (retail)",
        obligor_unit_quote=(
            "The number of obligors for retail products reflects account level "
            "information rather than individual borrowers."
        ),
        pd_band_scheme="bank's own",
    ),
    "nbc": Source(
        bank="nbc",
        file="nbc_2025q4_regcap.pdf",
        url=(
            "https://www.nbc.ca/content/dam/bnc/a-propos-de-nous/relations-investisseurs/"
            "resultats-trimestriels/2025/suppack-regulatory-capital-q4-2025.pdf"
        ),
        cr9_pages=(41, 42, 43, 44, 45, 46),
        table_title="CR9 – IRB - Backtesting of Probability of Default (PD) per Portfolio",
        obligor_unit="accounts (retail)",
        obligor_unit_quote="Represents the number of retail accounts.",
        pd_band_scheme="BCBS prescribed",
    ),
}

BANKS = tuple(SOURCES)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_sources_json(
    raw_dir: Path = RAW_DIR, out_path: Path = REPORTS_DIR / "sources.json"
) -> dict[str, dict[str, object]]:
    """Hash each raw PDF one at a time and write the source record."""
    record: dict[str, dict[str, object]] = {}
    for bank, source in SOURCES.items():
        entry: dict[str, object] = asdict(source)
        entry["cr9_pages"] = list(source.cr9_pages)
        path = raw_dir / source.file
        entry["sha256"] = sha256_of(path) if path.exists() else None
        entry["bytes"] = path.stat().st_size if path.exists() else None
        record[bank] = entry
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record
