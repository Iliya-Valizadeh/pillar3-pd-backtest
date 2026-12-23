"""The backtest the evaluation plan fixes: one Jeffreys test per band, then summaries.

Every rule here is from docs/eval_plan.md ("Measures for each band", "The test",
"Traffic lights" and "Portfolio summary"). The input is the parsed CR9 rows, one per
PD band, with the columns named by the template's letters:

- d: arithmetic average PD by obligors (a fraction), the PD that is tested
- c: exposure-weighted average PD, shown but not tested
- e: obligors at the end of the previous year, the count at the start
- g: obligors that defaulted in the year
- h: of which new obligors, not in the count at the start
- i: the bank's average historical annual default rate, shown as printed

Main count of defaults: k = g - h, out of n = e. Sensitivity: k = g.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import cache
from typing import Any

from scipy.stats import beta, binom

LEVEL = 0.95
AMBER = 0.05  # p_low below this is amber or red
RED = 0.01  # p_low below this is red
COLOURS = ("green", "amber", "red")


@dataclass(frozen=True)
class Test:
    """One band's Jeffreys interval and one-sided tests."""

    n: int
    k: int
    pd: float
    rate: float
    low: float
    high: float
    p_low: float  # small: more defaults than the PD allows for
    p_high: float  # small: fewer defaults than the PD allows for
    colour: str


def jeffreys_interval(k: int, n: int, level: float = LEVEL) -> tuple[float, float]:
    """Equal-tailed interval from Beta(k + 0.5, n - k + 0.5)."""
    _check_counts(k, n)
    tail = (1.0 - level) / 2.0
    a, b = k + 0.5, n - k + 0.5
    lo = 0.0 if k == 0 else float(beta.ppf(tail, a, b))
    hi = 1.0 if k == n else float(beta.ppf(1.0 - tail, a, b))
    return lo, hi


def p_low(k: int, n: int, pd: float) -> float:
    """Jeffreys test for a PD that is too low: P(rate <= PD) under Beta(k+.5, n-k+.5)."""
    _check_counts(k, n)
    return float(beta.cdf(pd, k + 0.5, n - k + 0.5))


def p_binomial(k: int, n: int, pd: float) -> float:
    """Exact one-sided binomial test for a PD that is too low: P(X >= k) at the PD.

    It is a cross-check on the Jeffreys test, not the plan's test. The Jeffreys p-value
    sits close to the mid-p value, so the exact test is the more cautious of the two.
    """
    _check_counts(k, n)
    return float(binom.sf(k - 1, n, pd))


def colour(p: float) -> str:
    if p < RED:
        return "red"
    if p < AMBER:
        return "amber"
    return "green"


def test_band(k: int, n: int, pd: float) -> Test | None:
    """The plan's test for one band. A band with no obligors at the start gets None."""
    if n == 0:
        return None
    if not 0.0 <= pd <= 1.0:
        raise ValueError(f"PD {pd} is not a fraction between 0 and 1")
    lo, hi = jeffreys_interval(k, n)
    pl = p_low(k, n, pd)
    return Test(
        n=n, k=k, pd=pd, rate=k / n, low=lo, high=hi, p_low=pl, p_high=1.0 - pl, colour=colour(pl)
    )


@cache
def alarm_threshold(n: int, pd: float, line: float = AMBER) -> int | None:
    """The smallest default count that turns a band amber or red, or None if none can.

    p_low falls as k rises, so the alarm is k >= k_star, the smallest k with
    p_low(k) < line.
    """
    if n == 0 or p_low(n, n, pd) >= line:
        return None
    lo, hi = 0, n  # p_low(hi) < line; find the smallest such k
    while lo < hi:
        mid = (lo + hi) // 2
        if p_low(mid, n, pd) < line:
            hi = mid
        else:
            lo = mid + 1
    return lo


def chance_of_alarm(n: int, pd: float, line: float = AMBER) -> float:
    """P(amber or red) for a band whose PD is right, if defaults were independent.

    The chance is the binomial tail at the PD from the alarm count. It is exact for the
    binomial model, which the plan says understates real noise.
    """
    k_star = alarm_threshold(n, pd, line)
    if k_star is None:
        return 0.0
    return float(binom.sf(k_star - 1, n, pd))


def _check_counts(k: int, n: int) -> None:
    if n <= 0 or not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n and n > 0, got k={k}, n={n}")


def _int(row: Mapping[str, Any], key: str) -> int:
    return int(float(row[key]))


def _float(row: Mapping[str, Any], key: str) -> float | None:
    value = row.get(key)
    if value is None or value == "":
        return None
    return float(value)


def is_aggregate(row: Mapping[str, Any]) -> bool:
    """A printed total of other portfolios (RBC's "Retail residential mortgages")."""
    return str(row.get("is_aggregate", "")).strip().lower() in ("true", "1")


def band_rows(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The per-band table: the main test, the sensitivity test and the shown columns.

    Aggregate rows are left out, so no default is counted twice (plan change of
    2026-11-16).
    """
    out: list[dict[str, Any]] = []
    for row in rows:
        if is_aggregate(row):
            continue
        n = _int(row, "e_obligors_start")
        g, h = _int(row, "g_defaulted"), _int(row, "h_new_defaulted")
        pd = _float(row, "d_arith_pd")
        nobody_left = str(row.get("f_obligors_end", "")) in ("0", "0.0")
        if pd is None and n > 0 and not nobody_left:
            raise ValueError(f"{row.get('bank')} {row.get('pd_range')}: no arithmetic PD")
        # A band with no obligors at the start gets no test (plan, "Traffic lights"). Such
        # a band may print no PD at all, and its default counts are kept as printed.
        # A PD printed as 0.00% is a placeholder for a band with no obligors at the end
        # of the year, not a prediction (plan change of 2026-11-16, after the first run).
        # RBC printed a dash in such a band until fiscal 2022 (plan change of 2026-12-22).
        no_pd = pd is None or (pd == 0.0 and n > 0)
        main = None if no_pd else test_band(max(g - h, 0) if n else 0, n, pd or 0.0)
        sens = None if no_pd or n == 0 else test_band(min(g, n), n, pd or 0.0)
        record: dict[str, Any] = {
            key: row.get(key)
            for key in (
                "bank",
                "year",
                "portfolio",
                "pd_range",
                "source_file",
                "pdf_page",
                "table_title",
                "note",
            )
        }
        record |= {
            "n_start": n,
            "defaults_main": g - h,
            "defaults_all": g,
            "pd_arith": pd,
            "pd_weighted": _float(row, "c_weighted_pd"),
            "hist_default_rate": _float(row, "i_hist_default_rate"),
            "expected_defaults": 0.0 if no_pd or pd is None else n * pd,
            "chance_of_alarm_if_pd_right": 0.0 if no_pd or pd is None else chance_of_alarm(n, pd),
        }
        if no_pd and n > 0:
            record |= {"colour": "no_pd"}
        elif main is None:
            record |= {"colour": "empty"}
        else:
            record |= {
                "rate": main.rate,
                "interval_low": main.low,
                "interval_high": main.high,
                "p_low": main.p_low,
                "p_high": main.p_high,
                "colour": main.colour,
                "p_binomial": p_binomial(main.k, n, main.pd),
                "colour_binomial": colour(p_binomial(main.k, n, main.pd)),
            }
        # The sensitivity count can exceed n when new obligors default; it is capped at n
        # and the cap is recorded, so it cannot pass silently.
        record["sensitivity_capped"] = g > n
        if sens is not None:
            record |= {
                "rate_all_defaults": sens.rate,
                "p_low_all_defaults": sens.p_low,
                "colour_all_defaults": sens.colour,
            }
        out.append(record)
    return out


def portfolio_summary(bands: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Per bank, year and portfolio: colour counts, defaults against expected defaults."""
    groups: dict[tuple[Any, Any, Any], list[dict[str, Any]]] = {}
    for b in bands:
        groups.setdefault((b["bank"], b["year"], b["portfolio"]), []).append(b)
    out = []
    for (bank, year, portfolio), rows in groups.items():
        observed = sum(int(r["defaults_main"]) for r in rows)
        expected = sum(float(r["expected_defaults"]) for r in rows)
        out.append(
            {
                "bank": bank,
                "year": year,
                "portfolio": portfolio,
                "bands": len(rows),
                **{c: sum(r["colour"] == c for r in rows) for c in (*COLOURS, "empty", "no_pd")},
                "defaults_main": observed,
                "expected_defaults": expected,
                "observed_over_expected": observed / expected if expected else None,
                "expected_alarms_if_pd_right": sum(
                    float(r["chance_of_alarm_if_pd_right"]) for r in rows
                ),
            }
        )
    return out


def overall(bands: list[dict[str, Any]], year: Any) -> dict[str, Any]:
    """The count of colours for one year, next to the count expected by chance alone."""
    rows = [b for b in bands if b["year"] == year]
    tested = [b for b in rows if b["colour"] in COLOURS]
    return {
        "year": year,
        "banks": sorted({str(b["bank"]) for b in rows}),
        "bands_tested": len(tested),
        "bands_empty": sum(b["colour"] == "empty" for b in rows),
        "bands_pd_printed_as_zero": sum(b["colour"] == "no_pd" for b in rows),
        **{c: sum(b["colour"] == c for b in tested) for c in COLOURS},
        "expected_amber_or_red_if_pd_right": sum(
            float(b["chance_of_alarm_if_pd_right"]) for b in tested
        ),
        "amber_or_red_exact_binomial": sum(
            b["colour_binomial"] in ("amber", "red") for b in tested
        ),
        "red_exact_binomial": sum(b["colour_binomial"] == "red" for b in tested),
        "colour_differs_under_exact_binomial": sum(
            b["colour_binomial"] != b["colour"] for b in tested
        ),
        "note": "defaults are treated as independent, which understates real noise",
    }
