"""The plan's test, checked against direct calculations that do not reuse the module."""

from __future__ import annotations

import math
from typing import Any

import pytest
from scipy.stats import beta, binom

from pillar3_pd_backtest import backtest as bt


def test_interval_matches_the_beta_quantiles() -> None:
    lo, hi = bt.jeffreys_interval(7, 400)
    assert lo == pytest.approx(beta.ppf(0.025, 7.5, 393.5))
    assert hi == pytest.approx(beta.ppf(0.975, 7.5, 393.5))
    assert lo < 7 / 400 < hi


def test_interval_ends_are_pinned_at_zero_and_all_defaults() -> None:
    assert bt.jeffreys_interval(0, 50)[0] == 0.0
    assert bt.jeffreys_interval(50, 50)[1] == 1.0


@pytest.mark.parametrize(("n", "p"), [(200, 0.02), (1000, 0.005), (5000, 0.1)])
def test_interval_covers_close_to_95_percent(n: int, p: float) -> None:
    """Exact coverage under the binomial: sum the chance of every k whose interval holds p."""
    lo_k = max(0, int(n * p - 12 * math.sqrt(n * p) - 5))
    hi_k = min(n, int(n * p + 12 * math.sqrt(n * p) + 5))
    covered = 0.0
    for k in range(lo_k, hi_k + 1):
        lo, hi = bt.jeffreys_interval(k, n)
        if lo <= p <= hi:
            covered += float(binom.pmf(k, n, p))
    assert 0.92 < covered < 0.98


def test_p_low_is_small_when_defaults_run_far_above_the_pd() -> None:
    assert bt.p_low(40, 1000, 0.02) < 0.01  # 4% seen against a 2% PD
    assert bt.p_low(20, 1000, 0.02) == pytest.approx(0.5, abs=0.05)
    assert bt.p_low(5, 1000, 0.02) > 0.99


def test_colour_lines_follow_the_plan() -> None:
    assert bt.colour(0.2) == "green"
    assert bt.colour(0.05) == "green"
    assert bt.colour(0.0499) == "amber"
    assert bt.colour(0.01) == "amber"
    assert bt.colour(0.0099) == "red"


def test_empty_band_gets_no_test() -> None:
    assert bt.test_band(0, 0, 0.01) is None


@pytest.mark.parametrize(("k", "n"), [(-1, 10), (11, 10), (0, -5)])
def test_bad_counts_are_refused(k: int, n: int) -> None:
    with pytest.raises(ValueError, match="k <= n"):
        bt.jeffreys_interval(k, n)


def test_pd_outside_zero_to_one_is_refused() -> None:
    with pytest.raises(ValueError, match="fraction"):
        bt.test_band(1, 10, 1.5)


@pytest.mark.parametrize(("n", "pd"), [(50, 0.02), (300, 0.004), (120, 0.3)])
def test_chance_of_alarm_matches_brute_force(n: int, pd: float) -> None:
    brute = sum(float(binom.pmf(k, n, pd)) for k in range(n + 1) if bt.p_low(k, n, pd) < 0.05)
    assert bt.chance_of_alarm(n, pd) == pytest.approx(brute, abs=1e-12)
    # A right PD looks too low about 5% of the time, but small bands can go above that,
    # which is why the report gives the expected count next to the real one.
    assert 0.0 < bt.chance_of_alarm(n, pd) < 0.1


def test_chance_of_alarm_edge_cases() -> None:
    assert bt.chance_of_alarm(0, 0.1) == 0.0
    assert bt.chance_of_alarm(1, 0.9) == 0.0  # even one default of one is not unusual


def _row(**kw: Any) -> dict[str, Any]:
    base = {
        "bank": "Bank A",
        "year": 2025,
        "portfolio": "Other retail",
        "pd_range": "0.75 to < 2.50",
        "source_file": "a.pdf",
        "pdf_page": 41,
        "table_title": "CR9",
        "c_weighted_pd": 0.013,
        "d_arith_pd": 0.012,
        "e_obligors_start": 10000,
        "f_obligors_end": 10100,
        "g_defaulted": 160,
        "h_new_defaulted": 10,
        "i_hist_default_rate": 0.011,
    }
    return base | kw


def test_band_rows_use_defaults_minus_new_defaults() -> None:
    rows = bt.band_rows([_row()])
    r = rows[0]
    assert r["defaults_main"] == 150 and r["defaults_all"] == 160
    assert r["rate"] == pytest.approx(0.015)
    assert r["expected_defaults"] == pytest.approx(120.0)
    assert r["p_low"] == pytest.approx(beta.cdf(0.012, 150.5, 9850.5))
    assert r["colour"] == "red"  # 150 against 120 expected on 10,000 obligors
    assert r["source_file"] == "a.pdf" and r["pdf_page"] == 41
    assert r["sensitivity_capped"] is False


def test_band_rows_read_csv_strings_and_mark_empty_bands() -> None:
    rows = bt.band_rows(
        [
            _row(
                e_obligors_start="0",
                g_defaulted="0",
                h_new_defaulted="0",
                d_arith_pd="0.5",
                i_hist_default_rate="",
            )
        ]
    )
    assert rows[0]["colour"] == "empty"
    assert rows[0]["hist_default_rate"] is None


def test_sensitivity_is_capped_when_new_defaults_exceed_the_start_count() -> None:
    rows = bt.band_rows([_row(e_obligors_start=5, g_defaulted=7, h_new_defaulted=3)])
    assert rows[0]["sensitivity_capped"] is True
    assert rows[0]["rate_all_defaults"] == 1.0


def test_missing_pd_is_refused() -> None:
    with pytest.raises(ValueError, match="no arithmetic PD"):
        bt.band_rows([_row(d_arith_pd="")])


def test_missing_pd_with_nobody_left_at_the_year_end_is_not_tested() -> None:
    (r,) = bt.band_rows([_row(d_arith_pd="", f_obligors_end="0", g_defaulted=0, h_new_defaulted=0)])
    assert r["colour"] == "no_pd" and r["expected_defaults"] == 0.0


def test_portfolio_summary_and_overall_counts() -> None:
    rows = bt.band_rows(
        [
            _row(),
            _row(pd_range="0.00 to < 0.15", d_arith_pd=0.001, g_defaulted=9, h_new_defaulted=0),
            _row(portfolio="QRR", e_obligors_start=0, g_defaulted=0, h_new_defaulted=0),
        ]
    )
    summary = {s["portfolio"]: s for s in bt.portfolio_summary(rows)}
    other = summary["Other retail"]
    assert other["bands"] == 2 and other["red"] == 1 and other["green"] == 1
    assert other["defaults_main"] == 159
    assert other["observed_over_expected"] == pytest.approx(159 / 130)
    assert summary["QRR"]["empty"] == 1 and summary["QRR"]["observed_over_expected"] is None
    total = bt.overall(rows, 2025)
    assert total["bands_tested"] == 2 and total["bands_empty"] == 1
    assert total["red"] == 1 and total["banks"] == ["Bank A"]
    assert 0 < total["expected_amber_or_red_if_pd_right"] < 0.2


def test_empty_band_with_no_pd_and_printed_defaults_is_kept_untested() -> None:
    """CIBC prints a dash for the start count and the PD, but 2 defaults, 1 new."""
    rows = bt.band_rows(
        [
            _row(
                e_obligors_start=0,
                g_defaulted=2,
                h_new_defaulted=1,
                d_arith_pd="",
                c_weighted_pd="",
                note="printed as is",
            )
        ]
    )
    r = rows[0]
    assert r["colour"] == "empty" and r["defaults_all"] == 2
    assert r["expected_defaults"] == 0.0 and r["note"] == "printed as is"


def test_aggregate_rows_are_left_out() -> None:
    rows = bt.band_rows([_row(), _row(portfolio="All mortgages", is_aggregate="True")])
    assert [r["portfolio"] for r in rows] == ["Other retail"]


def test_pd_printed_as_zero_is_not_tested() -> None:
    """RBC prints 0.00% for a band whose obligors all left it by the year end."""
    rows = bt.band_rows([_row(d_arith_pd=0.0, c_weighted_pd=0.0, g_defaulted=0, h_new_defaulted=0)])
    assert rows[0]["colour"] == "no_pd" and rows[0]["expected_defaults"] == 0.0
    total = bt.overall(rows, 2025)
    assert total["bands_tested"] == 0 and total["bands_pd_printed_as_zero"] == 1


@pytest.mark.parametrize(
    ("k", "n", "pd"), [(0, 100, 0.02), (3, 100, 0.02), (150, 10000, 0.012), (40, 1000, 0.02)]
)
def test_exact_binomial_test_is_the_more_cautious_of_the_two(k: int, n: int, pd: float) -> None:
    """binom.sf(k, ...) <= Jeffreys p_low <= binom.sf(k - 1, ...): the Beta shapes are ordered."""
    exact = bt.p_binomial(k, n, pd)
    assert exact == pytest.approx(sum(float(binom.pmf(j, n, pd)) for j in range(k, n + 1)))
    assert float(binom.sf(k, n, pd)) <= bt.p_low(k, n, pd) <= exact


def test_band_rows_carry_the_exact_binomial_colour() -> None:
    rows = bt.band_rows([_row(), _row(d_arith_pd=0.0, g_defaulted=0, h_new_defaulted=0)])
    assert rows[0]["p_binomial"] >= rows[0]["p_low"]
    assert rows[0]["colour_binomial"] in bt.COLOURS
    assert "colour_binomial" not in rows[1]  # a PD printed as zero is not tested


def test_overall_counts_the_colours_that_change_under_the_exact_binomial_test() -> None:
    # 150 against 120 expected on 10,000: red in both. 31 against 24 on 2,000: Jeffreys and
    # the exact test sit on either side of a line for some counts, so count what the rows say.
    rows = bt.band_rows([_row(), _row(e_obligors_start=2000, g_defaulted=33, h_new_defaulted=0)])
    total = bt.overall(rows, 2025)
    assert total["colour_differs_under_exact_binomial"] == sum(
        r["colour"] != r["colour_binomial"] for r in rows
    )
    assert total["amber_or_red_exact_binomial"] <= total["amber"] + total["red"]
    assert total["red_exact_binomial"] <= total["red"]
