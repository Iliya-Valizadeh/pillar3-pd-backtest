"""Offline demo: parse the short page samples in `tests/fixtures/` and print the rows.

It needs no PDFs, no downloads and no keys. It shows what the parsers return. It does
not compute default rates or compare any PD with defaults.
"""

from __future__ import annotations

from pathlib import Path

from pillar3_pd_backtest.parsers import PARSERS, Band
from pillar3_pd_backtest.sources import REPO

FIXTURES = REPO / "tests" / "fixtures"
SAMPLES = {
    "rbc": "rbc_sample.txt",
    "td": "td_sample.txt",
    "bns": "bns_sample.txt",
    "cibc": "cibc_sample.txt",
    "nbc": "nbc_sample.txt",
}


def load_samples(fixtures: Path = FIXTURES) -> list[Band]:
    rows: list[Band] = []
    for bank, name in SAMPLES.items():
        text = (fixtures / name).read_text(encoding="utf-8")
        rows.extend(PARSERS[bank](text, None))
    return rows


def format_table(rows: list[Band]) -> str:
    header = (
        f"{'bank':<5} {'page':>4} {'portfolio':<34} {'PD range':<17} "
        f"{'e start':>9} {'g defaulted':>11} {'h new':>7}"
    )
    lines = [header, "-" * len(header)]
    for r in rows:
        lines.append(
            f"{r.bank:<5} {r.pdf_page:>4} {r.portfolio[:34]:<34} {r.pd_range:<17} "
            f"{r.e_obligors_start:>9,} {r.g_defaulted:>11,} {r.h_new_defaulted:>7,}"
        )
    return "\n".join(lines)


def main() -> int:
    rows = load_samples()
    print("Band rows parsed from the committed page samples (no PDFs needed):")
    print(format_table(rows))
    print(f"\n{len(rows)} rows from {len(SAMPLES)} banks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
