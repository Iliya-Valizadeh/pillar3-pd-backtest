"""`make multiyear`: five years of table CR9, and how large the shared shock really is.

Follows docs/decisions/0003-use-five-years-of-tables.md. Reads reports/history_bands.csv
(fiscal 2021 to 2024) and reports/bands.csv (fiscal 2025) and writes:

- reports/multiyear_bands.csv: one row per PD band of a series, pooled over its years
- reports/multiyear_series.csv: one row per series and year
- reports/multiyear_summary.json: counts, the t-test, the shared shock and the checks
- docs/img/defaults_by_year.png: defaults as a share of the defaults the PDs predicted

A series is one portfolio of one bank followed over the years. The files that `make eval`
and `make wholesale` write are not touched. Floats are added with `fsum`, because plain `sum`
rounds differently in Python 3.11 and 3.12.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from math import fsum, sqrt
from pathlib import Path
from statistics import fmean, median, stdev, variance
from typing import Any

import numpy as np
from scipy.stats import chi2, norm, t

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import charts
from pillar3_pd_backtest import correlation as corr
from pillar3_pd_backtest import report as rp
from pillar3_pd_backtest import wholesale as wh

YEARS = (2021, 2022, 2023, 2024, 2025)
MIN_YEARS = 3
MIN_DEFAULTS = 10  # per year, for the shared-shock estimate
HISTORIES = 20_000
SEED = 20261222
CHUNK = 500  # histories drawn at once, to keep memory small
GROUPS = ("mortgages", "cards_and_lines", "other_retail", "companies")
SEGMENTS = {"retail": "retail", "wholesale": "business"}

Row = dict[str, Any]

# Printed names that belong to one series (decision 0003, "Matching portfolios over time").
SERIES = {
    ("rbc", "Retail residential mortgages excl. HELOCs"): "Mortgages without HELOCs",
    ("rbc", "Retail - Insured exposure secured by real estate"): "Mortgages without HELOCs",
    ("rbc", "Retail - Uninsured residential mortgages"): "Mortgages without HELOCs",
    ("rbc", "Retail – SME"): "Other retail",
    ("rbc", "Corporates - Specialised Lending"): "Corporates",
    ("cibc", "SME retail"): "Other retail",
    ("cibc", "Corporate specialized lending"): "Corporate",
    ("td", "Canadian Retail Insured"): "Canada Insured",
    ("td", "Canadian Retail Uninsured"): "Canada Uninsured",
    ("td", "U.S. Retail Uninsured"): "U.S. Uninsured",
}


def series_name(bank: str, portfolio: str) -> str:
    return SERIES.get((bank, portfolio), portfolio)


def group_of(segment: str, portfolio: str) -> str:
    """The shared-shock group. Banks and governments get a name of their own."""
    if segment == "wholesale":
        return wh.group_of(portfolio)
    kind = corr.portfolio_kind(portfolio)
    return {"mortgage": "mortgages", "qrre": "cards_and_lines", "other": "other_retail"}[kind]


def basel_rho(segment: str, portfolio: str, pd: float) -> float:
    return wh.basel_rho(pd) if segment == "wholesale" else corr.basel_rho(portfolio, pd)


def printed_rows(rows: Iterable[Mapping[str, Any]]) -> list[Row]:
    """The yearly test on every printed row, with the series and group added."""
    kept = [r for r in rows if int(r["year"]) in YEARS and not bt.is_aggregate(r)]
    out = bt.band_rows(kept)
    for raw, b in zip(kept, out, strict=True):
        b["year"] = int(b["year"])
        b["segment"] = raw["segment"]
        b["n_end"] = int(raw["f_obligors_end"])
        b["band"] = (float(raw["pd_low"]), float(raw["pd_high"]))
        b["series"] = series_name(str(b["bank"]), str(b["portfolio"]))
        b["group"] = group_of(str(b["segment"]), b["series"])
    return out


def _k(b: Mapping[str, Any]) -> int:
    return max(int(b["defaults_main"]), 0)


def join_bands(printed: Iterable[Mapping[str, Any]]) -> list[Row]:
    """One row per series, band and year. Only bands that can be tested alone are joined."""
    groups: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    for b in printed:
        if b["colour"] in bt.COLOURS:
            key = (b["bank"], b["segment"], b["series"], b["band"], b["year"])
            groups.setdefault(key, []).append(b)
    out = []
    for (bank, segment, series, band, year), rows in groups.items():
        n = sum(int(b["n_start"]) for b in rows)
        out.append(
            {
                "bank": bank,
                "segment": segment,
                "series": series,
                "group": rows[0]["group"],
                "band": band,
                "pd_range": rows[0]["pd_range"],
                "year": year,
                "n": n,
                "n_end": sum(int(b["n_end"]) for b in rows),
                "k": sum(_k(b) for b in rows),
                "pd": fsum(int(b["n_start"]) * float(b["pd_arith"]) for b in rows) / n,
            }
        )
    return out


def with_last_years_pd(printed: Sequence[Mapping[str, Any]]) -> list[Row]:
    """The same rows from 2022 on, with the PD that the report one year earlier printed.

    Scotiabank's business table prints the date of its PD (the start of the year), so it
    keeps its own. A joined PD is averaged by the obligors at the end of the earlier year.
    """
    before: dict[tuple[Any, ...], tuple[float, int]] = {}
    for b in printed:
        if b["pd_arith"] and int(b["n_end"]) > 0:
            key = (b["bank"], b["segment"], b["series"], b["band"], int(b["year"]) + 1)
            total, n = before.get(key, (0.0, 0))
            before[key] = (total + int(b["n_end"]) * float(b["pd_arith"]), n + int(b["n_end"]))
    keep_own = [
        b
        for b in printed
        if (b["bank"], b["segment"]) == ("bns", "wholesale") and b["year"] > YEARS[0]
    ]
    out = join_bands(keep_own)
    groups: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    for b in printed:
        key = (b["bank"], b["segment"], b["series"], b["band"], b["year"])
        if int(b["n_start"]) > 0 and key in before and key[:2] != ("bns", "wholesale"):
            groups.setdefault(key, []).append(b)
    for key, rows in groups.items():
        bank, segment, series, band, year = key
        out.append(
            {
                "bank": bank,
                "segment": segment,
                "series": series,
                "group": rows[0]["group"],
                "band": band,
                "pd_range": rows[0]["pd_range"],
                "year": year,
                "n": sum(int(b["n_start"]) for b in rows),
                "n_end": sum(int(b["n_end"]) for b in rows),
                "k": sum(_k(b) for b in rows),
                "pd": before[key][0] / before[key][1],
            }
        )
    return out


def regraded(b: Mapping[str, Any]) -> bool:
    """The number of obligors more than doubled or more than halved during the year."""
    return bool(b["n_end"] > 2 * b["n"] or 2 * b["n_end"] < b["n"])


def pool(joined: Iterable[Mapping[str, Any]]) -> list[Row]:
    """Defaults and obligors added over the years, PD averaged by obligors, then the test."""
    groups: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    for b in joined:
        groups.setdefault((b["bank"], b["segment"], b["series"], b["band"]), []).append(b)
    out = []
    for (bank, segment, series, band), rows in groups.items():
        if len(rows) < MIN_YEARS:
            continue
        rows = sorted(rows, key=lambda b: int(b["year"]))
        n, k = sum(int(b["n"]) for b in rows), sum(int(b["k"]) for b in rows)
        expected = fsum(int(b["n"]) * float(b["pd"]) for b in rows)
        test = bt.test_band(k, n, expected / n)
        assert test is not None  # n is above zero in every joined row
        exact = bt.p_binomial(k, n, test.pd)
        out.append(
            {
                "bank": bank,
                "segment": segment,
                "series": series,
                "group": rows[0]["group"],
                "band": band,
                "pd_range": rows[-1]["pd_range"],
                "years": [int(b["year"]) for b in rows],
                "ns": [int(b["n"]) for b in rows],
                "pds": [float(b["pd"]) for b in rows],
                "n": n,
                "k": k,
                "pd": test.pd,
                "expected_defaults": expected,
                "rate": test.rate,
                "p_low": test.p_low,
                "colour": test.colour,
                "colour_binomial": bt.colour(exact),
                "chance_of_alarm_if_pd_right": bt.chance_of_alarm(n, test.pd),
            }
        )
    return out


def counts(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    tested = [b for b in rows if b["colour"] in bt.COLOURS]
    return {
        "bands_tested": len(tested),
        **{c: sum(b["colour"] == c for b in tested) for c in bt.COLOURS},
        "amber_or_red": sum(b["colour"] in ("amber", "red") for b in tested),
        "expected_amber_or_red_if_pd_right": fsum(
            float(b["chance_of_alarm_if_pd_right"]) for b in tested
        ),
    }


def series_years(printed: Iterable[Mapping[str, Any]]) -> list[Row]:
    """All bands of a series added together, one row per year. No row is left out.

    National Bank's 2023 table shows no financial institutions at the start of the year, so
    that series has no rate for 2023.
    """
    groups: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    for b in printed:
        groups.setdefault((b["bank"], b["segment"], b["series"], b["year"]), []).append(b)
    out = []
    for (bank, segment, series, year), rows in sorted(groups.items(), key=lambda kv: kv[0]):
        n, k = sum(int(b["n_start"]) for b in rows), sum(_k(b) for b in rows)
        expected = fsum(float(b["expected_defaults"]) for b in rows)
        out.append(
            {
                "bank": bank,
                "segment": segment,
                "series": series,
                "group": rows[0]["group"],
                "year": year,
                "n": n,
                "k": k,
                "expected_defaults": expected,
                "rate": k / n if n else None,
                "pd": expected / n if n else None,
                "ratio": k / expected if expected else None,
            }
        )
    return out


def by_series(years: Iterable[Mapping[str, Any]]) -> list[list[Mapping[str, Any]]]:
    groups: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    for s in years:
        groups.setdefault((s["bank"], s["segment"], s["series"]), []).append(s)
    return [sorted(rows, key=lambda s: int(s["year"])) for rows in groups.values()]


def ratio_test(ratios: Sequence[float]) -> tuple[float, str]:
    """One-sided t-test that the mean ratio is one, against a mean above one."""
    if len(ratios) < MIN_YEARS:
        raise ValueError(f"need {MIN_YEARS} years, got {len(ratios)}")
    gap, spread = fmean(ratios) - 1.0, stdev(ratios)
    if spread == 0.0:
        p = 1.0 if gap <= 0 else 0.0
    else:
        p = float(t.sf(gap / (spread / sqrt(len(ratios))), len(ratios) - 1))
    return p, bt.colour(p)


def series_tests(years: Iterable[Mapping[str, Any]]) -> list[Row]:
    out = []
    for rows in by_series(years):
        ratios = [float(s["ratio"]) for s in rows if s["ratio"] is not None]
        k = sum(int(s["k"]) for s in rows)
        expected = fsum(float(s["expected_defaults"]) for s in rows)
        p, colour = ratio_test(ratios) if len(ratios) >= MIN_YEARS else (None, "not tested")
        out.append(
            {
                **{key: rows[0][key] for key in ("bank", "segment", "series", "group")},
                "defaults": k,
                "expected_defaults": expected,
                "observed_over_expected": k / expected if expected else None,
                "mean_yearly_ratio": fmean(ratios) if ratios else None,
                "years_above_pd": sum(r > 1 for r in ratios),
                "years_with_a_ratio": len(ratios),
                "p_mean_ratio": p,
                "colour_mean_ratio": colour,
            }
        )
    return out


# The shared shock


def probit_rate(k: int, n: int) -> float:
    return float(norm.ppf((k + 0.5) / (n + 1)))


def shock_variance(rows: Sequence[Mapping[str, Any]], *, net_of_pd: bool = False) -> float:
    """V of one series: the yearly variance on the normal scale, less the counting noise."""
    xs, noise = [], []
    for s in rows:
        n, k = int(s["n"]), int(s["k"])
        x = probit_rate(k, n)
        p = (k + 0.5) / (n + 1)
        noise.append(p * (1 - p) / (n * float(norm.pdf(x)) ** 2))
        xs.append(x - float(norm.ppf(float(s["pd"]))) if net_of_pd else x)
    return variance(xs) - fmean(noise)


def rho_from_variance(v: float) -> float:
    """In a large portfolio, V = rho / (1 - rho)."""
    return v / (1.0 + v) if v > 0 else 0.0


def variance_range(v: float, years: int, level: float = 0.95) -> tuple[float, float]:
    """The chi-square range of a variance from one shared shock a year."""
    df, tail, v = years - 1, (1.0 - level) / 2.0, max(v, 0.0)
    return df * v / float(chi2.ppf(1 - tail, df)), df * v / float(chi2.ppf(tail, df))


def estimate_shock(years: Iterable[Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """The correlation of each group: the plain average of its series' V."""
    series = by_series(years)
    out: dict[str, dict[str, Any]] = {}
    for group in GROUPS:
        mine = [rows for rows in series if rows[0]["group"] == group]
        used = [
            rows
            for rows in mine
            if len(rows) == len(YEARS) and all(int(s["k"]) >= MIN_DEFAULTS for s in rows)
        ]
        if not used:
            out[group] = {"series": len(mine), "series_used": 0, "rho": None}
            continue
        v = fmean(shock_variance(rows) for rows in used)
        low, high = variance_range(v, len(YEARS))
        # Obligor-weighted, so it is the value Basel would use for the average obligor.
        pairs = [(int(s["n"]), s) for rows in used for s in rows]
        segment = str(used[0][0]["segment"])
        basel = fsum(
            n * basel_rho(segment, str(s["series"]), float(s["pd"])) for n, s in pairs
        ) / sum(n for n, _ in pairs)
        out[group] = {
            "series": len(mine),
            "series_used": len(used),
            "variance": v,
            "rho": rho_from_variance(v),
            "rho_low": rho_from_variance(low),
            "rho_high": rho_from_variance(high),
            "rho_net_of_pd": rho_from_variance(
                fmean(shock_variance(rows, net_of_pd=True) for rows in used)
            ),
            "basel_rho_at_average_pd": basel,
        }
    return out


def fitted_rho(shock: Mapping[str, Mapping[str, Any]], key: str) -> Callable[..., float]:
    """A rho lookup from the estimates. Banks and governments use the companies' value."""

    def rho(b: Mapping[str, Any], pd: float) -> float:
        group = b["group"] if b["group"] in shock else "companies"
        return float(shock[group][key] or 0.0)

    return rho


def basel_rho_of(b: Mapping[str, Any], pd: float) -> float:
    return basel_rho(str(b["segment"]), str(b.get("series", "")), pd)


def expected_in_one_year(printed: Iterable[Mapping[str, Any]], rho: Callable[..., float]) -> float:
    return fsum(
        corr.chance_of_alarm_shared_shock(
            int(b["n_start"]), float(b["pd_arith"]), rho(b, float(b["pd_arith"]))
        )
        for b in printed
        if b["colour"] in bt.COLOURS
    )


def simulate_pooled(
    pooled: Sequence[Mapping[str, Any]],
    rho: Callable[..., float],
    *,
    histories: int = HISTORIES,
    seed: int = SEED,
) -> dict[str, float]:
    """Amber or red pooled bands if every PD were right: one shock a year, all bands share it."""
    rng = np.random.default_rng(seed)
    cells = [
        (i, int(year), int(n), float(pd), rho(b, float(pd)))
        for i, b in enumerate(pooled)
        for year, n, pd in zip(b["years"], b["ns"], b["pds"], strict=True)
    ]
    band = np.array([c[0] for c in cells])
    starts = np.flatnonzero(np.r_[True, np.diff(band) > 0])
    year = np.array([YEARS.index(c[1]) for c in cells])
    n, pd, r = (np.array([c[j] for c in cells]) for j in (2, 3, 4))
    base, load, scale = norm.ppf(pd), np.sqrt(r), np.sqrt(1.0 - r)
    lines = [bt.alarm_threshold(int(b["n"]), float(b["pd"])) for b in pooled]
    alarm_at = np.array([np.inf if k is None else k for k in lines])
    totals = []
    for first in range(0, histories, CHUNK):
        size = min(CHUNK, histories - first)
        z = rng.standard_normal((size, len(YEARS)))
        p = norm.cdf((base - load * z[:, year]) / scale)
        k = np.add.reduceat(rng.binomial(n, p), starts, axis=1)
        totals.append((k >= alarm_at).sum(axis=1))
    found = np.concatenate(totals)
    return {
        "mean": float(found.mean()),
        "low": float(np.percentile(found, 5)),
        "high": float(np.percentile(found, 95)),
    }


def side_counts(pooled: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """Pooled bands below their PD, and colours that change under the exact binomial test."""
    return {
        "bands_with_fewer_defaults_than_pd": sum(b["k"] < b["expected_defaults"] for b in pooled),
        "colours_changed_by_binomial": sum(b["colour"] != b["colour_binomial"] for b in pooled),
    }


def segment_summary(
    printed: Sequence[Row], shock: Mapping[str, Mapping[str, Any]], segment: str
) -> dict[str, Any]:
    mine = [b for b in printed if b["segment"] == segment]
    joined = join_bands(mine)
    pooled = pool(joined)
    years = series_years(mine)
    tests = series_tests(years)
    rhos = {
        "estimated": fitted_rho(shock, "rho"),
        "top_of_range": fitted_rho(shock, "rho_high"),
        "basel": basel_rho_of,
    }
    by_year = {}
    for year in YEARS:
        rows = [b for b in mine if b["year"] == year]
        obligors = sum(int(b["n_start"]) for b in rows)
        defaults = sum(_k(b) for b in rows)
        expected = fsum(float(b["expected_defaults"]) for b in rows)
        by_year[str(year)] = {
            **counts(rows),
            **{
                f"expected_amber_or_red_{name}_rho": expected_in_one_year(rows, rho)
                for name, rho in rhos.items()
            },
            "defaults": defaults,
            "expected_defaults": expected,
            "default_rate": defaults / obligors,
            "mean_pd": expected / obligors,
            "robustness": wh.without_each_bank(rows, year),
            "median_series_ratio": median(
                float(r["ratio"]) for r in years if r["year"] == year and r["ratio"] is not None
            ),
        }
    timing = pool(with_last_years_pd(mine))
    same = pool([b for b in joined if b["year"] > YEARS[0]])
    steady = pool([b for b in joined if not regraded(b)])
    return {
        "by_year": by_year,
        "pooled": {
            **counts(pooled),
            **side_counts(pooled),
            "chance_with_shared_shock": {
                name: simulate_pooled(pooled, rho) for name, rho in rhos.items()
            },
        },
        "pooled_with_last_years_pd": counts(timing),
        "pooled_2022_to_2025": counts(same),
        "pooled_without_regraded_years": {
            **counts(steady),
            "band_years_left_out": sum(regraded(b) for b in joined),
            "band_years": len(joined),
        },
        "series": {
            "series": len(tests),
            "fewer_defaults_than_pd": sum(
                s["observed_over_expected"] is not None and s["observed_over_expected"] < 1
                for s in tests
            ),
            "single_years": sum(int(s["years_with_a_ratio"]) for s in tests),
            "single_years_above_pd": sum(int(s["years_above_pd"]) for s in tests),
            "mean_ratio_tested": sum(s["colour_mean_ratio"] in bt.COLOURS for s in tests),
            "mean_ratio_amber": sum(s["colour_mean_ratio"] == "amber" for s in tests),
            "mean_ratio_red": sum(s["colour_mean_ratio"] == "red" for s in tests),
        },
        "by_series": tests,
    }


def _named(rows: Iterable[Mapping[str, Any]]) -> list[Row]:
    return [{**b, "bank": rp.NAMES.get(str(b["bank"]), str(b["bank"]))} for b in rows]


def _flat(b: Mapping[str, Any]) -> Row:
    """A pooled band as one CSV row, without the per-year lists."""
    row = {k: v for k, v in b.items() if k not in ("band", "ns", "pds", "years")}
    return {**row, "years": len(b["years"])}


def load(reports: Path) -> list[Row]:
    rows: list[Row] = []
    for name in ("history_bands.csv", "bands.csv"):
        for segment in SEGMENTS:
            rows += rp.read_segment(reports / name, segment)
    # bands.csv also holds the copy of 2024 that National Bank prints in its 2025 report.
    return [r for r in rows if f"{r['year']}q4" in str(r["source_file"])]


def run(root: Path = rp.ROOT, *, draw: bool = True) -> dict[str, Any]:
    reports = root / "reports"
    printed = printed_rows(load(reports))
    years = series_years(printed)
    shock = estimate_shock(years)
    summary: dict[str, Any] = {
        "years": list(YEARS),
        "shared_shock": shock,
        **{label: segment_summary(printed, shock, segment) for segment, label in SEGMENTS.items()},
    }
    for label in SEGMENTS.values():
        summary[label]["by_series"] = _named(summary[label]["by_series"])
    pooled = pool(join_bands(printed))
    rp.write_bands(_named(_flat(b) for b in pooled), reports / "multiyear_bands.csv")
    rp.write_bands(_named(years), reports / "multiyear_series.csv")
    text = json.dumps(rp._round(summary), indent=2) + rp.LF
    (reports / "multiyear_summary.json").write_text(text, encoding="utf-8", newline=rp.LF)
    if draw:
        ratios = {
            label: [
                float(summary[label]["by_year"][str(y)]["robustness"]["defaults_over_predicted"])
                for y in YEARS
            ]
            for label in SEGMENTS.values()
        }
        charts.plot_years(YEARS, ratios, root / "docs" / "img" / "defaults_by_year.png")
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=rp.ROOT)
    summary = rp._round(run(ap.parse_args(argv).root))
    for group, values in summary["shared_shock"].items():
        print(group, json.dumps(values))
    for label in SEGMENTS.values():
        part = {k: v for k, v in summary[label].items() if k != "by_series"}
        print(label, json.dumps(part, indent=1))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
