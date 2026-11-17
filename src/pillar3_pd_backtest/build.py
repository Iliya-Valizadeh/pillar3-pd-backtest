"""Build the band table: extract (if needed), parse five banks, validate, write reports.

Run with `python -m pillar3_pd_backtest.build` or `make data`. It writes
`reports/bands.csv` and `reports/sources.json` and prints row counts only.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
from collections.abc import Sequence
from pathlib import Path

from pillar3_pd_backtest.extract import extract_bank
from pillar3_pd_backtest.parsers import PARSERS, Band
from pillar3_pd_backtest.sources import (
    BANKS,
    INTERIM_DIR,
    RAW_DIR,
    REPORTS_DIR,
    SOURCES,
    write_sources_json,
)

EXTRA_COLUMNS = ["obligor_unit", "pd_band_scheme"]


def write_bands_csv(rows: list[Band], path: Path) -> None:
    columns = [f.name for f in dataclasses.fields(Band)] + EXTRA_COLUMNS
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            record = dataclasses.asdict(row)
            source = SOURCES[row.bank]
            record["obligor_unit"] = source.obligor_unit
            record["pd_band_scheme"] = source.pd_band_scheme
            writer.writerow(record)


def build(
    *,
    refresh: bool = False,
    raw_dir: Path = RAW_DIR,
    interim_dir: Path = INTERIM_DIR,
    reports_dir: Path = REPORTS_DIR,
) -> list[Band]:
    """Extract, parse and validate every bank, then write the report files."""
    rows: list[Band] = []
    for bank in BANKS:
        path = extract_bank(bank, raw_dir=raw_dir, interim_dir=interim_dir, refresh=refresh)
        text = path.read_text(encoding="utf-8")
        rows.extend(PARSERS[bank](text))
    write_bands_csv(rows, reports_dir / "bands.csv")
    write_sources_json(raw_dir, reports_dir / "sources.json")
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh", action="store_true", help="extract the pages from the PDFs again"
    )
    args = parser.parse_args(argv)
    rows = build(refresh=args.refresh)
    for bank in BANKS:
        mine = [r for r in rows if r.bank == bank]
        retail = sum(1 for r in mine if r.segment == "retail")
        print(f"{bank}: {retail} retail bands, {len(mine) - retail} wholesale bands")
    print(f"wrote reports/bands.csv ({len(rows)} rows) and reports/sources.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
