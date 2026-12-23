"""`make bmo`: the same five-year test on BMO, from reports saved by hand in a browser.

Follows docs/decisions/0004-add-bmo-as-its-own-test.md. Reads the CR9 pages of the five
fourth quarter reports and writes:

- reports/bmo_bands.csv: every printed band, one row each
- reports/bmo_pooled.csv: each band with its five years added together
- reports/bmo_summary.json: the counts, the checks on the printed totals and the sources
- docs/img/bmo_defaults_by_year.png

The files for the other five banks are not touched. The size of the shared shock comes from
those banks, so BMO is a fresh check on it.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from pillar3_pd_backtest import charts
from pillar3_pd_backtest import multiyear as my
from pillar3_pd_backtest import report as rp
from pillar3_pd_backtest.extract import extract_pages
from pillar3_pd_backtest.history import count_repeats
from pillar3_pd_backtest.parsers.base import (
    Band,
    ParseError,
    is_dash,
    split_pages,
    to_fraction,
    to_int,
    validate_bands,
)
from pillar3_pd_backtest.sources import INTERIM_DIR, RAW_DIR, sha256_of

BANK = "bmo"
URL = "https://www.bmo.com/ir/qtrinfo/1/{year}-q4/{file}"
# PDF pages of table CR9. The first two hold the report's own year.
PAGES: dict[int, tuple[int, ...]] = {
    2021: (61, 62, 63, 64),
    2022: (61, 62, 63, 64),
    2023: (88, 89, 90, 91),
    2024: (96, 97),
    2025: (95, 96),
}
RETAIL = (
    "Residential mortgages and HELOCs",
    "Other retail",
    "Qualifying revolving retail",
    "Retail small-and-medium-sized entities",
)
BUSINESS = ("Corporate", "Sovereign", "Bank", "Purchased receivables")
# Counted by hand: five bands in a retail portfolio and 14 in a business one.
BANDS_IN = {**dict.fromkeys(RETAIL, 5), **dict.fromkeys(BUSINESS, 14)}

_YEAR_RE = re.compile(r"\bQ4 (\d{4})$")
_ROW_RE = re.compile(
    r"^.*?(?P<range>≤ ?\d+\.\d\d|> ?\d+\.\d\d to (?:[≤<] ?)?\d+\.\d\d) .*?"
    r"(?P<c>\d+\.\d\d%) (?P<d>\d+\.\d\d%) (?P<rest>.+)$"
)
_SUM_RE = re.compile(r"^(?P<name>Sub-total|Total \(.*\)) \d+ (?P<counts>\S+ \S+ \S+ \S+)$")


@dataclasses.dataclass(frozen=True)
class PrintedTotal:
    year: int
    pdf_page: int
    name: str
    counts: tuple[int, int, int, int]


def file_name(year: int) -> str:
    return f"SuppRegCapitalDisclosure_Q4{year % 100}.pdf"


def pd_bounds(pd_range: str) -> tuple[float, float]:
    """'≤ 0.05' or '> 0.05 to 0.20' as fractions."""
    low, high = (["0.00", *re.findall(r"\d+\.\d\d", pd_range)])[-2:]
    return float(to_fraction(low) or 0.0), float(to_fraction(high) or 0.0)


def _counts(tokens: Sequence[str]) -> tuple[int, int, int, int]:
    e, f, g, h = (to_int(t) for t in tokens)
    return e, f, g, h


def parse(text: str, source_file: str) -> tuple[list[Band], list[PrintedTotal]]:
    """Every band of the pages, and the totals BMO prints under them."""
    rows: list[Band] = []
    totals: list[PrintedTotal] = []
    for page, raw_lines in split_pages(text):
        lines = [ln.strip().replace(" %", "%") for ln in raw_lines if ln.strip()]
        years = [int(m.group(1)) for ln in lines[:3] if (m := _YEAR_RE.search(ln))]
        if len(years) != 1:
            raise ParseError(f"bmo page {page}: no year in the heading")
        year, title, portfolio = years[0], lines[0], ""
        for line in lines:
            if line in BANDS_IN:
                portfolio = line
                continue
            total = _SUM_RE.match(line)
            if total:
                name = portfolio if total["name"] == "Sub-total" else total["name"]
                counts = _counts(total["counts"].split())
                totals.append(PrintedTotal(year, page, name, counts))
                continue
            row = _ROW_RE.match(line)
            if row is None:
                if line.count("%") > 1 and not line.startswith("Default"):
                    raise ParseError(f"bmo page {page}: cannot read {line!r}")
                continue
            tokens = row["rest"].split()
            if len(tokens) != 5 or not portfolio:
                raise ParseError(f"bmo page {page}: expected 5 numbers in {line!r}")
            low, high = pd_bounds(row["range"])
            e, f, g, h = _counts(tokens[:4])
            rows.append(
                Band(
                    bank=BANK,
                    source_file=source_file,
                    pdf_page=page,
                    table_title=title,
                    year=year,
                    portfolio=portfolio,
                    segment="retail" if portfolio in RETAIL else "wholesale",
                    pd_range=row["range"],
                    pd_low=low,
                    pd_high=high,
                    c_weighted_pd=to_fraction(row["c"]),
                    d_arith_pd=to_fraction(row["d"]),
                    e_obligors_start=e,
                    f_obligors_end=f,
                    g_defaulted=g,
                    h_new_defaulted=h,
                    i_hist_default_rate=None if is_dash(tokens[4]) else to_fraction(tokens[4]),
                )
            )
    for page in {b.pdf_page for b in rows}:
        for name in {b.portfolio for b in rows if b.pdf_page == page}:
            found = sum(b.pdf_page == page and b.portfolio == name for b in rows)
            if found != BANDS_IN[name]:
                raise ParseError(f"bmo page {page}: {found} bands in {name!r}")
    return validate_bands(rows), totals


def check_totals(rows: Iterable[Band], totals: Iterable[PrintedTotal]) -> list[dict[str, Any]]:
    """The printed totals that the bands above them do not add up to."""
    rows, wrong = list(rows), []
    for t in totals:
        whole_page = t.name.startswith("Total")
        mine = [b for b in rows if b.pdf_page == t.pdf_page and b.year == t.year]
        mine = [b for b in mine if whole_page or b.portfolio == t.name]
        added = tuple(
            sum(int(getattr(b, column)) for b in mine)
            for column in ("e_obligors_start", "f_obligors_end", "g_defaulted", "h_new_defaulted")
        )
        if added != t.counts:
            wrong.append({**dataclasses.asdict(t), "counts": list(t.counts), "added": list(added)})
    return wrong


def read_year(
    year: int, *, raw_dir: Path = RAW_DIR, interim_dir: Path = INTERIM_DIR
) -> tuple[list[Band], list[PrintedTotal]]:
    path = interim_dir / f"{BANK}_{year}_cr9_pages.txt"
    if not path.exists():
        text = extract_pages(raw_dir / file_name(year), PAGES[year])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return parse(path.read_text(encoding="utf-8"), file_name(year))


def build(
    *, root: Path = rp.ROOT, raw_dir: Path = RAW_DIR, interim_dir: Path = INTERIM_DIR
) -> dict[str, Any]:
    """Read the five reports, check them, and write the printed bands."""
    parsed = {y: read_year(y, raw_dir=raw_dir, interim_dir=interim_dir) for y in PAGES}
    own = [b for y, (rows, _) in parsed.items() for b in rows if b.year == y]
    wrong = [w for y, (rows, totals) in parsed.items() for w in check_totals(rows, totals)]
    repeats = {}
    for y in PAGES:
        if y + 1 in PAGES:
            again = [b for b in parsed[y + 1][0] if b.year == y]
            if again:
                repeats[str(y)] = count_repeats([b for b in own if b.year == y], again)
    with (root / "reports" / "bmo_bands.csv").open("w", newline="", encoding="utf-8") as f:
        columns = [field.name for field in dataclasses.fields(Band)]
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(dataclasses.asdict(b) for b in own)
    return {
        "reports": [
            {
                "year": y,
                "file": file_name(y),
                "url": URL.format(year=y, file=file_name(y)),
                "cr9_pages": list(pages),
                "sha256": sha256_of(raw_dir / file_name(y))
                if (raw_dir / file_name(y)).exists()
                else None,
            }
            for y, pages in PAGES.items()
        ],
        "bands": len(own),
        "retail_bands": sum(b.segment == "retail" for b in own),
        "printed_totals": sum(len(totals) for _, totals in parsed.values()),
        "printed_totals_that_do_not_add_up": wrong,
        "years_printed_twice": repeats,
    }


def followed(series: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    """Portfolios with enough years to test, and those with fewer defaults than predicted."""
    kept = [s for s in series if s["years_with_a_ratio"] >= my.MIN_YEARS]
    fewer = sum(s["observed_over_expected"] < 1 for s in kept)
    return {"portfolios": len(kept), "fewer_defaults_than_pd": fewer}


def analyse(root: Path = rp.ROOT) -> dict[str, Any]:
    """The tests of decision 0003 on BMO alone."""
    reports = root / "reports"
    path = reports / "bmo_bands.csv"
    printed = my.printed_rows(
        [row for segment in my.SEGMENTS for row in rp.read_segment(path, segment)]
    )
    others = json.loads((reports / "multiyear_summary.json").read_text(encoding="utf-8"))
    shock: Mapping[str, Mapping[str, Any]] = others["shared_shock"]
    out: dict[str, Any] = {
        label: my.segment_summary(printed, shock, segment) for segment, label in my.SEGMENTS.items()
    }
    out["six_banks"] = {
        label: followed(others[label]["by_series"] + out[label]["by_series"])
        for label in my.SEGMENTS.values()
    }
    pooled = my.pool(my.join_bands(printed))
    rp.write_bands([my._flat(b) for b in pooled], reports / "bmo_pooled.csv")
    return out


def run(
    root: Path = rp.ROOT,
    *,
    raw_dir: Path = RAW_DIR,
    interim_dir: Path = INTERIM_DIR,
    draw: bool = True,
) -> dict[str, Any]:
    sources = build(root=root, raw_dir=raw_dir, interim_dir=interim_dir)
    summary = {"years": list(PAGES), "sources": sources, **analyse(root)}
    text = json.dumps(rp._round(summary), indent=2, ensure_ascii=False) + rp.LF
    (root / "reports" / "bmo_summary.json").write_text(text, encoding="utf-8", newline=rp.LF)
    if draw:
        ratios = {
            label: [
                float(summary[label]["by_year"][str(y)]["robustness"]["defaults_over_predicted"])
                for y in PAGES
            ]
            for label in my.SEGMENTS.values()
        }
        path = root / "docs" / "img" / "bmo_defaults_by_year.png"
        charts.plot_years(tuple(PAGES), ratios, path, who="BMO")
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=rp.ROOT)
    summary = rp._round(run(ap.parse_args(argv).root))
    print(json.dumps({k: v for k, v in summary["sources"].items() if k != "reports"}, indent=1))
    for label in my.SEGMENTS.values():
        part = summary[label]
        for year, row in part["by_year"].items():
            keys = ("bands_tested", "amber", "red", "defaults", "expected_defaults")
            print(label, year, {k: row[k] for k in keys})
        print(label, "pooled", json.dumps(part["pooled"]))
        for s in part["by_series"]:
            print(label, s["series"], s["defaults"], s["expected_defaults"], s["years_above_pd"])
    print("six banks", json.dumps(summary["six_banks"]))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
