"""`make wholesale`: the same backtest on the company, bank and government bands.

Follows docs/decisions/0002-test-the-business-loan-bands-too.md. Reads reports/bands.csv and
writes reports/wholesale_bands.csv and reports/wholesale_summary.json. The retail files are
not touched.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from math import exp
from pathlib import Path
from typing import Any

from scipy.stats import beta

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import correlation as corr
from pillar3_pd_backtest import report as rp

GROUPS = ("companies", "banks", "governments")
RHO_LOW, RHO_HIGH, RHO_K = 0.12, 0.24, 50.0  # corporates, sovereigns and banks (CRE31.5)


def group_of(portfolio: str) -> str:
    """Companies, banks or governments, from the name the bank prints."""
    name = portfolio.lower()
    if "corporate" in name or "receivable" in name:
        return "companies"
    if "sovereign" in name:
        return "governments"
    if "bank" in name or "financial institution" in name:
        return "banks"
    raise ValueError(f"unknown wholesale portfolio: {portfolio}")


def basel_rho(pd: float) -> float:
    """Basel asset correlation for wholesale loans, without the small company cut."""
    w = (1.0 - exp(-RHO_K * pd)) / (1.0 - exp(-RHO_K))
    return RHO_LOW * w + RHO_HIGH * (1.0 - w)


def highest_rate_not_ruled_out(k: int, n: int, level: float = 0.95) -> float:
    """One-sided exact binomial upper limit for a default rate."""
    return 1.0 if k >= n else float(beta.ppf(level, k + 1, n - k))


def summarise(bands: Sequence[Mapping[str, Any]], year: int) -> dict[str, Any]:
    tested = [b for b in bands if b["year"] == year and b["colour"] in bt.COLOURS]
    n = sum(int(b["n_start"]) for b in tested)
    k = sum(max(int(b["defaults_main"]), 0) for b in tested)
    expected = sum(float(b["expected_defaults"]) for b in tested)
    return {
        "bands_tested": len(tested),
        **{c: sum(b["colour"] == c for b in tested) for c in bt.COLOURS},
        "amber_or_red": sum(b["colour"] in ("amber", "red") for b in tested),
        "expected_amber_or_red_if_pd_right": sum(
            float(b["chance_of_alarm_if_pd_right"]) for b in tested
        ),
        "expected_amber_or_red_basel_rho": corr.expected_alarms(
            tested, year, lambda b: basel_rho(float(b["pd_arith"]))
        ),
        "bands_with_no_default": sum(int(b["defaults_main"]) <= 0 for b in tested),
        "borrowers": n,
        "defaults": k,
        "expected_defaults": expected,
        "default_rate": k / n if n else None,
        "mean_pd": expected / n if n else None,
        "highest_rate_not_ruled_out": highest_rate_not_ruled_out(k, n) if n else None,
    }


def without_each_bank(bands: Sequence[Mapping[str, Any]], year: int) -> dict[str, Any]:
    """Defaults over predicted defaults, with one bank left out at a time.

    Added after the first run, because one bank holds a large share of the predicted
    defaults. The lowest and highest ratio are given, not which bank gives them.
    """
    rows = [b for b in bands if b["year"] == year and b["colour"] in bt.COLOURS]

    def ratio(keep: list[Mapping[str, Any]], key: str) -> float:
        expected = sum(float(b["expected_defaults"]) for b in keep)
        return sum(max(int(b[key]), 0) for b in keep) / expected

    left_out = [
        ratio([b for b in rows if b["bank"] != bank], "defaults_main")
        for bank in {str(b["bank"]) for b in rows}
        if any(b["bank"] != bank for b in rows)
    ]
    return {
        "defaults_over_predicted": ratio(rows, "defaults_main"),
        "defaults_over_predicted_with_new_defaults": ratio(rows, "defaults_all"),
        "lowest_with_a_bank_left_out": min(left_out, default=None),
        "highest_with_a_bank_left_out": max(left_out, default=None),
    }


def run(root: Path = rp.ROOT) -> dict[str, Any]:
    reports = root / "reports"
    bands = bt.band_rows(rp.read_segment(reports / "bands.csv", "wholesale"))
    for b in bands:
        b["bank"] = rp.NAMES.get(str(b["bank"]), str(b["bank"]))
        b["group"] = group_of(str(b["portfolio"]))
    summary: dict[str, Any] = {}
    for year in sorted({int(b["year"]) for b in bands}):
        ports = [p for p in bt.portfolio_summary(bands) if p["year"] == year]
        with_pd = [p for p in ports if p["observed_over_expected"] is not None]
        summary[str(year)] = {
            "all": summarise(bands, year),
            **{g: summarise([b for b in bands if b["group"] == g], year) for g in GROUPS},
            "robustness": without_each_bank(bands, year),
            "portfolios": len(with_pd),
            "portfolios_fewer_defaults_than_pd": sum(
                p["observed_over_expected"] < 1 for p in with_pd
            ),
            "by_portfolio": ports,
        }
    rp.write_bands(bands, reports / "wholesale_bands.csv")
    text = json.dumps(rp._round(summary), indent=2) + rp.LF
    (reports / "wholesale_summary.json").write_text(text, encoding="utf-8", newline=rp.LF)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=rp.ROOT)
    for year, s in run(ap.parse_args(argv).root).items():
        for g in ("all", *GROUPS):
            print(year, g, json.dumps(rp._round(s[g])))
        print(year, "robustness", json.dumps(rp._round(s["robustness"])))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
