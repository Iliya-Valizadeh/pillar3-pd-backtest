"""`make eval`: the plan's backtest from reports/bands.csv, then the charts and the page.

Reads the parsed CR9 rows and the source table, runs the test in backtest.py on every
retail band, and writes:

- reports/backtest_bands.csv: one row per band, with its source file and page
- reports/backtest_summary.json: colour counts against chance, per year, bank and
  portfolio, and the sensitivity count with new defaults kept in
- docs/img/cr9_<bank>.png: one chart per bank for the primary year
- site/index.html and site/img/: the static page (built, not published)

It needs only the two committed report files, so CI can rerun it.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path
from typing import Any

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import charts
from pillar3_pd_backtest import correlation as corr

ROOT = Path(__file__).resolve().parents[2]
PRIMARY_YEAR = 2025
LF = "\n"  # same bytes on Windows and in CI
NAMES = {
    "bns": "Scotiabank",
    "cibc": "CIBC",
    "nbc": "National Bank",
    "rbc": "RBC",
    "td": "TD",
    "bmo": "BMO",
}


def read_segment(bands_csv: Path, segment: str) -> list[dict[str, Any]]:
    with bands_csv.open(encoding="utf-8", newline="") as f:
        rows: list[dict[str, Any]] = [r for r in csv.DictReader(f) if r["segment"] == segment]
    for r in rows:
        r["year"] = int(r["year"])
    return rows


def read_retail(bands_csv: Path) -> list[dict[str, Any]]:
    return read_segment(bands_csv, "retail")


def bank_counts(bands: list[dict[str, Any]], year: int) -> list[dict[str, Any]]:
    out = []
    for bank in sorted({str(b["bank"]) for b in bands if b["year"] == year}):
        rows = [b for b in bands if b["bank"] == bank and b["year"] == year]
        tested = [b for b in rows if b["colour"] in bt.COLOURS]
        out.append(
            {
                "bank": bank,
                "year": year,
                "bands_tested": len(tested),
                "bands_empty": sum(b["colour"] == "empty" for b in rows),
                "bands_pd_printed_as_zero": sum(b["colour"] == "no_pd" for b in rows),
                **{c: sum(b["colour"] == c for b in tested) for c in bt.COLOURS},
                "expected_amber_or_red_if_pd_right": sum(
                    float(b["chance_of_alarm_if_pd_right"]) for b in tested
                ),
                "sensitivity_amber_or_red": sum(
                    b.get("colour_all_defaults") in ("amber", "red") for b in tested
                ),
            }
        )
    return out


def write_bands(bands: list[dict[str, Any]], path: Path) -> None:
    keys: list[str] = []
    for b in bands:
        keys += [k for k in b if k not in keys]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        writer.writeheader()
        for b in bands:
            writer.writerow({k: _fmt(b.get(k)) for k in keys})


def _fmt(v: Any) -> Any:
    return f"{v:.6g}" if isinstance(v, float) else v


def _round(v: Any) -> Any:
    if isinstance(v, float):
        return float(f"{v:.6g}")
    if isinstance(v, dict):
        return {k: _round(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_round(x) for x in v]
    return v


def run(root: Path = ROOT, *, draw: bool = True) -> dict[str, Any]:
    reports = root / "reports"
    sources = json.loads((reports / "sources.json").read_text(encoding="utf-8"))
    bands = bt.band_rows(read_retail(reports / "bands.csv"))
    for b in bands:
        b["bank"] = NAMES.get(str(b["bank"]), str(b["bank"]))
    years = sorted({int(b["year"]) for b in bands})
    summary: dict[str, Any] = {
        "primary_year": PRIMARY_YEAR,
        "rules": {
            "test": "one-sided Jeffreys test for a PD that is too low",
            "amber_below": bt.AMBER,
            "red_below": bt.RED,
            "defaults": "defaulted obligors minus new defaulted obligors",
            "pd": "arithmetic average PD by obligors",
            "aggregate_rows": "left out",
        },
        "overall": [bt.overall(bands, y) for y in years],
        "by_bank": [row for y in years for row in bank_counts(bands, y)],
        "by_portfolio": bt.portfolio_summary(bands),
        "notes": sorted({str(b["note"]) for b in bands if b.get("note")}),
    }
    for o in summary["overall"]:
        ports = [
            p
            for p in summary["by_portfolio"]
            if p["year"] == o["year"] and p.get("observed_over_expected") is not None
        ]
        o |= corr.summarise(bands, o["year"])
        o["amber_or_red"] = o["amber"] + o["red"]
        o["portfolios"] = len(ports)
        o["portfolios_fewer_defaults_than_pd"] = sum(p["observed_over_expected"] < 1 for p in ports)
        o["sensitivity_amber_or_red"] = sum(
            b["sensitivity_amber_or_red"] for b in summary["by_bank"] if b["year"] == o["year"]
        )
    reports.mkdir(exist_ok=True)
    write_bands(bands, reports / "backtest_bands.csv")
    (reports / "backtest_summary.json").write_text(
        json.dumps(_round(summary), indent=2) + LF, encoding="utf-8", newline=LF
    )

    if not draw:  # the tests that only compare the numbers skip the slow charts
        return summary

    img, site = root / "docs" / "img", root / "site"
    (site / "img").mkdir(parents=True, exist_ok=True)
    per_bank = []
    units = {NAMES.get(k, k): str(v.get("obligor_unit", "not stated")) for k, v in sources.items()}
    for row in bank_counts(bands, PRIMARY_YEAR):
        name = str(row["bank"])
        chart = charts.chart_name(name)
        charts.plot_bank(name, PRIMARY_YEAR, bands, units.get(name, "not stated"), img / chart)
        shutil.copyfile(img / chart, site / "img" / chart)
        per_bank.append(
            {
                "bank": name,
                "unit": units.get(name, "not stated"),
                "bands": row["bands_tested"],
                "green": row["green"],
                "amber": row["amber"],
                "red": row["red"],
                "expected": row["expected_amber_or_red_if_pd_right"],
                "chart": chart,
            }
        )
    primary = next(o for o in summary["overall"] if o["year"] == PRIMARY_YEAR)
    (site / "index.html").write_text(
        charts.page_html(primary, per_bank), encoding="utf-8", newline=LF
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args(argv)
    summary = run(args.root)
    for o in summary["overall"]:
        print(json.dumps(_round(o)))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
