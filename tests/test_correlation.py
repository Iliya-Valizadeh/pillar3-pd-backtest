"""Shared-shock chance counts, checked against a simulation and against known limits."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
from scipy.stats import norm

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import correlation as corr


@pytest.mark.parametrize(
    ("portfolio", "kind"),
    [
        ("Retail - Insured exposure secured by real estate", "mortgage"),
        ("Residential Mortgages and HELOCs – uninsured", "mortgage"),
        ("Canada Uninsured", "mortgage"),
        ("HELOCs", "mortgage"),
        ("Real estate secured personal lending", "mortgage"),
        ("Qualifying Revolving Retail (QRR)", "qrre"),
        ("Retail - qualifying revolving (QRRE)", "qrre"),
        ("Other Retail Exposures", "other"),
        ("SME retail", "other"),
        ("Retail – SME", "other"),
    ],
)
def test_portfolio_kind_from_the_names_banks_print(portfolio: str, kind: str) -> None:
    assert corr.portfolio_kind(portfolio) == kind


def test_basel_rho_values() -> None:
    assert corr.basel_rho("HELOCs", 0.02) == 0.15
    assert corr.basel_rho("Qualifying revolving retail", 0.02) == 0.04
    assert corr.basel_rho("Other retail", 0.0) == pytest.approx(0.16)
    assert corr.basel_rho("Other retail", 0.9) == pytest.approx(0.03, abs=1e-6)
    low, high = corr.basel_rho("Other retail", 0.01), corr.basel_rho("Other retail", 0.05)
    assert 0.03 < high < low < 0.16  # falls as the PD rises


def test_the_default_rate_given_the_shock_averages_to_the_pd() -> None:
    z = np.linspace(-8, 8, 16001)
    for pd, rho in [(0.002, 0.15), (0.03, 0.04), (0.2, 0.10)]:
        p = corr.default_rate_given_shock(pd, rho, z)
        mean = float(np.sum((p[1:] * norm.pdf(z[1:]) + p[:-1] * norm.pdf(z[:-1])) / 2 * np.diff(z)))
        assert mean == pytest.approx(pd, rel=1e-6)


def test_no_shared_shock_gives_the_independent_chance() -> None:
    assert corr.chance_of_alarm_shared_shock(5000, 0.03, 0.0) == bt.chance_of_alarm(5000, 0.03)


def test_a_shared_shock_makes_a_false_alarm_more_likely() -> None:
    """Not monotone in rho: the default rate gets right-skewed, so its median drops below the
    PD and the chance of an alarm falls again once rho is large. Every rho beats rho = 0."""
    n, pd = 200_000, 0.02
    independent = corr.chance_of_alarm_shared_shock(n, pd, 0.0)
    for rho in (0.01, 0.05, 0.15):
        assert corr.chance_of_alarm_shared_shock(n, pd, rho) > 2 * independent


@pytest.mark.parametrize(("n", "pd", "rho"), [(5000, 0.03, 0.10), (800, 0.15, 0.04)])
def test_the_integral_matches_a_simulation(n: int, pd: float, rho: float) -> None:
    """Draw a shock, then a binomial count, and count the alarms. No shared code but k_star."""
    k_star = bt.alarm_threshold(n, pd)
    assert k_star is not None
    rng = np.random.default_rng(20261208)
    z = rng.standard_normal(400_000)
    k = rng.binomial(n, corr.default_rate_given_shock(pd, rho, z))
    simulated = float(np.mean(k >= k_star))
    assert corr.chance_of_alarm_shared_shock(n, pd, rho) == pytest.approx(simulated, abs=0.004)


def test_edge_cases_and_bad_input() -> None:
    assert corr.chance_of_alarm_shared_shock(1, 0.9, 0.1) == 0.0  # no count can alarm
    assert corr.chance_of_alarm_shared_shock(100, 1.0, 0.1) == 0.0
    with pytest.raises(ValueError, match="rho"):
        corr.chance_of_alarm_shared_shock(100, 0.02, 1.0)
    with pytest.raises(ValueError, match="PD"):
        corr.chance_of_alarm_shared_shock(100, 0.0, 0.1)


def _bands() -> list[dict[str, Any]]:
    base = {"year": 2025, "colour": "green", "portfolio": "Other retail", "bank": "A"}
    return [
        base | {"n_start": 40_000, "pd_arith": 0.004},
        base | {"n_start": 9_000, "pd_arith": 0.02, "colour": "red"},
        base | {"n_start": 800, "pd_arith": 0.15, "portfolio": "HELOCs"},
        base | {"n_start": 500, "pd_arith": 0.3, "colour": "empty"},  # not tested
        base | {"n_start": 7_000, "pd_arith": 0.01, "year": 2024},  # another year
    ]


def test_expected_alarms_sum_the_tested_bands_of_one_year() -> None:
    bands = _bands()
    flat = corr.expected_alarms(bands, 2025, 0.0)
    assert flat == pytest.approx(
        sum(bt.chance_of_alarm(b["n_start"], b["pd_arith"]) for b in bands[:3])
    )
    assert corr.expected_alarms(bands, 2025, 0.05) > flat
    assert corr.expected_alarms(bands, 2025, corr.basel_rho_of_band) > flat


def test_the_flat_rho_that_matches_a_count_gives_back_that_count() -> None:
    bands = _bands()
    target = corr.expected_alarms(bands, 2025, 0.05)
    rho = corr.flat_rho_for_count(bands, 2025, target)
    assert rho is not None and 0.0 < rho <= 0.05 + 1e-6  # the smallest rho that reaches it
    assert corr.expected_alarms(bands, 2025, rho) == pytest.approx(target, rel=1e-3)
    assert corr.flat_rho_for_count(bands, 2025, 0.0) is None  # below the independent count
    assert corr.flat_rho_for_count(bands, 2025, 1000.0) is None  # out of reach
    assert corr.flat_rho_for_count(bands, 2030, 1.0) is None  # no tested bands


def test_summarise_keys() -> None:
    out = corr.summarise(_bands(), 2025)
    assert set(out["expected_amber_or_red_by_flat_rho"]) == {"0.01", "0.02", "0.05", "0.10", "0.15"}
    assert out["expected_amber_or_red_basel_rho"] > corr.expected_alarms(_bands(), 2025, 0.0)
    assert "flat_rho_matching_observed_amber_or_red" in out
