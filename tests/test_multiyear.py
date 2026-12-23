"""The five-year test on made-up rows, checked against direct calculations."""

from __future__ import annotations

from collections import Counter
from statistics import fmean
from typing import Any

import numpy as np
import pytest
from scipy.stats import norm, ttest_1samp

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import correlation as corr
from pillar3_pd_backtest import multiyear as my
from pillar3_pd_backtest import report as rp


def raw(year: int = 2021, **kw: Any) -> dict[str, Any]:
    row = {
        "bank": "td",
        "year": year,
        "segment": "retail",
        "portfolio": "Other Retail",
        "pd_range": "0.15 to <0.25",
        "pd_low": 0.0015,
        "pd_high": 0.0025,
        "c_weighted_pd": 0.002,
        "d_arith_pd": 0.002,
        "e_obligors_start": 10_000,
        "f_obligors_end": 10_000,
        "g_defaulted": 20,
        "h_new_defaulted": 0,
        "i_hist_default_rate": 0.002,
        "is_aggregate": "False",
        "source_file": f"td_{year}q4.pdf",
    }
    return row | kw


def series_row(year: int, n: int, k: int, pd: float = 0.02, **kw: Any) -> dict[str, Any]:
    row = {"bank": "a", "segment": "retail", "series": "Other", "group": "other_retail"}
    return row | {"year": year, "n": n, "k": k, "pd": pd} | kw


def test_every_printed_name_lands_in_a_five_year_series() -> None:
    """Names only: no counts or PDs are read here."""
    rows = my.printed_rows(my.load(rp.ROOT / "reports"))
    years: dict[tuple[str, str, str], set[int]] = {}
    for b in rows:
        years.setdefault((b["bank"], b["segment"], b["series"]), set()).add(b["year"])
    assert all(seen == set(my.YEARS) for seen in years.values())
    assert Counter(segment for _, segment, _ in years) == {"retail": 20, "wholesale": 17}


def test_joined_bands_add_counts_and_weight_the_pd() -> None:
    small: dict[str, Any] = {"portfolio": "SME retail", "bank": "cibc", "e_obligors_start": 1000}
    rows = [
        raw(bank="cibc", portfolio="Other retail", e_obligors_start=3000),
        raw(**small, d_arith_pd=0.006, g_defaulted=8, h_new_defaulted=1),
    ]
    (b,) = my.join_bands(my.printed_rows(rows))
    assert (b["n"], b["k"]) == (4000, 27)
    assert b["pd"] == pytest.approx((3000 * 0.002 + 1000 * 0.006) / 4000)


def test_a_different_pd_range_is_not_joined() -> None:
    rows = [
        raw(bank="cibc", portfolio="Other retail"),
        raw(bank="cibc", portfolio="SME retail", pd_high=0.0035),
    ]
    assert len(my.join_bands(my.printed_rows(rows))) == 2


def test_pooling_adds_the_years_and_needs_three() -> None:
    rows = [raw(2021), raw(2022, g_defaulted=40, d_arith_pd=0.003), raw(2023, d_arith_pd=0)]
    assert my.pool(my.join_bands(my.printed_rows(rows))) == []  # a PD of zero is not tested
    rows += [raw(2024, e_obligors_start=20_000, g_defaulted=70)]
    (b,) = my.pool(my.join_bands(my.printed_rows(rows)))
    assert (b["years"], b["n"], b["k"]) == ([2021, 2022, 2024], 40_000, 130)
    assert b["pd"] == pytest.approx((20 + 30 + 40) / 40_000)
    assert b["p_low"] == pytest.approx(bt.p_low(130, 40_000, b["pd"]))
    assert b["colour"] == "red"


def test_a_band_with_defaults_but_no_start_count_counts_in_the_series_only() -> None:
    rows = my.printed_rows([raw(), raw(pd_low=0.0025, e_obligors_start=0, g_defaulted=5)])
    assert [b["k"] for b in my.join_bands(rows)] == [20]
    (s,) = my.series_years(rows)
    assert (s["n"], s["k"]) == (10_000, 25)
    assert s["ratio"] == pytest.approx(25 / 20)


def test_last_years_pd_moves_one_year_and_scotiabank_business_keeps_its_own() -> None:
    rows = [raw(2021, d_arith_pd=0.001), raw(2022, d_arith_pd=0.0, f_obligors_end=0)]
    (b,) = my.with_last_years_pd(my.printed_rows(rows))
    assert (b["year"], b["pd"]) == (2022, pytest.approx(0.001))
    bns = {"bank": "bns", "segment": "wholesale", "portfolio": "Corporate - Other"}
    rows = [raw(2021, d_arith_pd=0.001, **bns), raw(2022, d_arith_pd=0.004, **bns)]
    (b,) = my.with_last_years_pd(my.printed_rows(rows))
    assert (b["year"], b["pd"]) == (2022, pytest.approx(0.004))


@pytest.mark.parametrize(("end", "out"), [(201, True), (200, False), (50, False), (49, True)])
def test_regraded_means_more_than_doubled_or_halved(end: int, out: bool) -> None:
    assert my.regraded({"n": 100, "n_end": end}) is out


def test_ratio_test_matches_scipy() -> None:
    ratios = [1.2, 1.5, 0.9, 1.4, 1.6]
    p, colour = my.ratio_test(ratios)
    assert p == pytest.approx(ttest_1samp(ratios, 1.0, alternative="greater").pvalue)
    assert colour == bt.colour(p)
    assert my.ratio_test([0.0] * 5) == (1.0, "green")
    with pytest.raises(ValueError, match="3 years"):
        my.ratio_test([1.0, 1.1])


def test_series_without_predicted_defaults_gets_no_ratio_test() -> None:
    rows = [raw(y, e_obligors_start=0, f_obligors_end=5, g_defaulted=0) for y in my.YEARS[1:]]
    rows.append(raw(2021))
    years = my.series_years(my.printed_rows(rows))
    assert years[1]["rate"] is None and years[1]["ratio"] is None
    (s,) = my.series_tests(years)
    assert s["colour_mean_ratio"] == "not tested" and s["years_with_a_ratio"] == 1


@pytest.mark.parametrize("rho", [0.01, 0.08])
def test_the_estimator_finds_a_known_correlation(rho: float) -> None:
    """Draw many five-year series from the model and average the estimated variance."""
    rng = np.random.default_rng(7)
    n, pd, series = 50_000, 0.02, 1500
    p = corr.default_rate_given_shock(pd, rho, rng.standard_normal((series, 5)))
    draws = rng.binomial(n, p)
    v = fmean(
        my.shock_variance([series_row(y, n, int(k)) for y, k in enumerate(row)]) for row in draws
    )
    assert my.rho_from_variance(v) == pytest.approx(rho, rel=0.08)


def test_no_shock_gives_a_variance_near_zero() -> None:
    rng = np.random.default_rng(8)
    draws = rng.binomial(20_000, 0.01, size=(1500, 5))
    v = fmean(
        my.shock_variance([series_row(y, 20_000, int(k)) for y, k in enumerate(row)])
        for row in draws
    )
    assert abs(v) < 1e-4
    assert my.rho_from_variance(-0.1) == 0.0


def test_net_of_pd_takes_out_a_shift_that_the_pd_already_shows() -> None:
    pds = [0.01, 0.012, 0.02, 0.03, 0.035]
    rows = [series_row(i, 10**6, round(10**6 * p), p) for i, p in enumerate(pds)]
    assert my.shock_variance(rows) > 0.03
    assert my.shock_variance(rows, net_of_pd=True) == pytest.approx(0.0, abs=1e-4)


def test_variance_range_covers_95_percent_of_draws() -> None:
    v = np.random.default_rng(9).standard_normal((4000, 5)).var(axis=1, ddof=1)
    inside = [low <= 1.0 <= high for low, high in (my.variance_range(float(x), 5) for x in v)]
    assert fmean(inside) == pytest.approx(0.95, abs=0.015)


def test_shock_needs_ten_defaults_in_every_year() -> None:
    good = [series_row(y, 10_000, 200 + 10 * i) for i, y in enumerate(my.YEARS)]
    thin = [series_row(y, 10_000, 9 if y == 2023 else 50, series="B") for y in my.YEARS]
    out = my.estimate_shock(good + thin)
    assert (out["other_retail"]["series"], out["other_retail"]["series_used"]) == (2, 1)
    assert out["mortgages"] == {"series": 0, "series_used": 0, "rho": None}
    assert out["other_retail"]["rho_low"] <= out["other_retail"]["rho"]
    assert out["other_retail"]["rho"] <= out["other_retail"]["rho_high"]


def pooled_band(years: list[int], n: int, pd: float) -> dict[str, Any]:
    size = len(years)
    band = {"group": "other_retail", "segment": "retail", "series": "Other", "years": years}
    return band | {"ns": [n] * size, "pds": [pd] * size, "n": n * size, "pd": pd}


def test_simulation_without_a_shock_matches_the_binomial_count() -> None:
    bands = [pooled_band(list(my.YEARS), n, pd) for n, pd in ((4000, 0.01), (900, 0.05))]
    out = my.simulate_pooled(bands, lambda b, pd: 0.0, histories=20_000, seed=1)
    exact = sum(bt.chance_of_alarm(b["n"], b["pd"]) for b in bands)
    assert out["mean"] == pytest.approx(exact, abs=0.01)


def test_simulation_of_one_year_matches_the_integral() -> None:
    bands = [pooled_band([2023], 20_000, 0.01), pooled_band([2023], 3000, 0.04)]
    out = my.simulate_pooled(bands, lambda b, pd: 0.05, histories=20_000, seed=2)
    exact = sum(corr.chance_of_alarm_shared_shock(b["n"], b["pd"], 0.05) for b in bands)
    assert out["mean"] == pytest.approx(exact, abs=0.03)
    assert out["low"] == 0.0 and out["high"] == 2.0  # the bands move together


def test_banks_and_governments_borrow_the_companies_value() -> None:
    rho = my.fitted_rho({"companies": {"rho": 0.02}, "mortgages": {"rho": None}}, "rho")
    assert rho({"group": "banks"}, 0.01) == 0.02
    assert rho({"group": "mortgages"}, 0.01) == 0.0


def test_groups_and_basel_values() -> None:
    assert my.group_of("retail", "HELOCs") == "mortgages"
    assert my.group_of("retail", "Qualifying revolving retail") == "cards_and_lines"
    assert my.group_of("wholesale", "Corporate - U.S.") == "companies"
    assert my.basel_rho("retail", "HELOCs", 0.01) == corr.RHO_MORTGAGE
    assert my.basel_rho("wholesale", "Corporate", 1e-9) == pytest.approx(0.24)
    assert my.probit_rate(50, 100) == pytest.approx(float(norm.ppf(0.5)))
