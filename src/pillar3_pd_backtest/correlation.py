"""How often a right PD still shows amber or red when defaults share a common shock.

The plan's chance count (docs/eval_plan.md, "Reading the colours") treats the defaults
of one band as independent, so the count in a band is binomial at the PD. A bad year
raises defaults in many accounts at once. This module adds that: the one-factor model
behind the Basel capital formula. Given one shock z, the default chance of an obligor is

    p(z) = Phi((Phi^-1(PD) - sqrt(rho) * z) / sqrt(1 - rho)),   z ~ N(0, 1)

Averaged over z, p(z) equals the PD, so the PD stays right on average and only the
spread of one year's default rate widens. The chance of amber or red for a band is the
binomial alarm chance at p(z), averaged over z. The expected count of amber or red
bands is the sum of those chances. That needs no joint model of the bands, because an
expected value adds up whatever the link between the bands.

One year of CR9 gives no data to fit rho from, so here rho is not fitted (multiyear.py
estimates it from five years). It is set from the Basel retail rules (BCBS, "Basel
Framework", CRE31): 0.15 for residential real estate, 0.04 for qualifying revolving retail,
and a PD-based value from 0.03 to 0.16 for other retail. The same code also runs a flat
rho, and solves for the flat rho at which the expected count equals a given count. That is
a reading aid, not an estimate of the banks' real correlation.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from math import exp
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, norm

from pillar3_pd_backtest import backtest as bt

Z_LIMIT = 6.0  # the normal mass beyond 6 standard deviations is about 2e-9
Z_POINTS = 4001  # a step of 0.003: finer than the alarm chance changes, even for n in millions

RHO_MORTGAGE = 0.15  # residential real estate (CRE31.9)
RHO_QRRE = 0.04  # qualifying revolving retail (CRE31.10)
OTHER_RETAIL_LOW, OTHER_RETAIL_HIGH, OTHER_RETAIL_K = 0.03, 0.16, 35.0  # (CRE31.11)

SCAN_FROM, SCAN_TO, SCAN_STEP = 1e-6, 0.5, 4.0  # the grid for flat_rho_for_count
FLAT_RHOS = (0.01, 0.02, 0.05, 0.10, 0.15)
MORTGAGE_WORDS = ("mortgage", "real estate", "heloc", "insured", "uninsured")
QRRE_WORDS = ("revolving", "qrr")


def portfolio_kind(portfolio: str) -> str:
    """ "mortgage", "qrre" or "other", from the portfolio name the bank prints."""
    name = portfolio.lower()
    if any(w in name for w in QRRE_WORDS):
        return "qrre"
    if any(w in name for w in MORTGAGE_WORDS):
        return "mortgage"
    return "other"


def basel_rho(portfolio: str, pd: float) -> float:
    """The Basel retail asset correlation for this portfolio and PD."""
    kind = portfolio_kind(portfolio)
    if kind == "mortgage":
        return RHO_MORTGAGE
    if kind == "qrre":
        return RHO_QRRE
    k = OTHER_RETAIL_K
    w = (1.0 - exp(-k * pd)) / (1.0 - exp(-k))
    return OTHER_RETAIL_LOW * w + OTHER_RETAIL_HIGH * (1.0 - w)


def default_rate_given_shock(pd: float, rho: float, z: Any) -> Any:
    """The default chance of one obligor when the shock is z (a number or an array)."""
    return norm.cdf((norm.ppf(pd) - np.sqrt(rho) * z) / np.sqrt(1.0 - rho))


def chance_of_alarm_shared_shock(n: int, pd: float, rho: float) -> float:
    """P(amber or red) for a band whose PD is right, when defaults share one shock.

    With rho = 0 it is bt.chance_of_alarm. For any rho above 0 it is higher, because one
    year's default rate swings further from the PD. It is not rising all the way: the rate
    gets right-skewed, so for a large rho the chance falls again. Numerical integration over
    z on a fixed grid.
    """
    if not 0.0 <= rho < 1.0:
        raise ValueError(f"rho {rho} must be at least 0 and below 1")
    if not 0.0 < pd <= 1.0:
        raise ValueError(f"PD {pd} must be above 0 and at most 1")
    if pd == 1.0:
        return 0.0  # every obligor defaults, so no count is too high
    if rho == 0.0:
        return bt.chance_of_alarm(n, pd)
    k_star = bt.alarm_threshold(n, pd)
    if k_star is None:
        return 0.0
    z = np.linspace(-Z_LIMIT, Z_LIMIT, Z_POINTS)
    p_z = default_rate_given_shock(pd, rho, z)
    alarm = binom.sf(k_star - 1, n, p_z)
    f = alarm * norm.pdf(z)
    return float(np.sum((f[1:] + f[:-1]) / 2.0 * np.diff(z)))


def _tested(bands: Iterable[Mapping[str, Any]], year: Any) -> list[Mapping[str, Any]]:
    return [b for b in bands if b["year"] == year and b["colour"] in bt.COLOURS]


def expected_alarms(
    bands: Iterable[Mapping[str, Any]], year: Any, rho: float | Callable[[Mapping[str, Any]], float]
) -> float:
    """Expected count of amber or red bands in one year, if every PD were right.

    `rho` is one flat value or a function of the band row.
    """
    total = 0.0
    for b in _tested(bands, year):
        r = rho(b) if callable(rho) else rho
        total += chance_of_alarm_shared_shock(int(b["n_start"]), float(b["pd_arith"]), r)
    return total


def basel_rho_of_band(band: Mapping[str, Any]) -> float:
    return basel_rho(str(band["portfolio"]), float(band["pd_arith"]))


def flat_rho_for_count(
    bands: Sequence[Mapping[str, Any]], year: Any, target: float
) -> float | None:
    """The smallest flat rho at which the expected alarm count reaches `target`, or None.

    The expected count climbs fast for a small rho, peaks, then slowly falls, so it is
    scanned up a grid of rho and solved inside the first cell that crosses `target`. None
    when `target` is below the independent count or the count never reaches it. The result
    is a reading aid: it treats every alarm as caused by the shared shock.
    """
    tested = _tested(bands, year)
    if not tested:
        return None

    def gap(rho: float) -> float:
        return expected_alarms(tested, year, rho) - target

    if gap(0.0) > 0:
        return None
    previous, rho = 0.0, SCAN_FROM
    while rho <= SCAN_TO:
        if gap(rho) >= 0:
            return float(brentq(gap, previous, rho, xtol=1e-9, rtol=1e-6))
        previous, rho = rho, rho * SCAN_STEP
    return None


def summarise(bands: Sequence[Mapping[str, Any]], year: Any) -> dict[str, Any]:
    """The expected count of amber or red bands under shared shocks, for the summary."""
    observed = sum(b["colour"] in ("amber", "red") for b in _tested(bands, year))
    return {
        "expected_amber_or_red_basel_rho": expected_alarms(bands, year, basel_rho_of_band),
        "expected_amber_or_red_by_flat_rho": {
            f"{r:.2f}": expected_alarms(bands, year, r) for r in FLAT_RHOS
        },
        "flat_rho_matching_observed_amber_or_red": flat_rho_for_count(bands, year, observed),
    }
