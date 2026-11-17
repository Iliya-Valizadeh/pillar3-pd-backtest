"""CIBC parser on a sample copied from PDF page 59."""

from __future__ import annotations

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.parsers import cibc
from pillar3_pd_backtest.parsers.base import join_split_numbers

rows = cibc.parse(fixture_text("cibc_sample.txt"))


def test_total_rows_are_not_bands() -> None:
    assert [r.portfolio for r in rows] == ["Real estate secured personal lending"] * 3 + [
        "Other retail"
    ]


def test_labels() -> None:
    r = rows[1]
    assert (r.bank, r.pdf_page, r.year, r.segment) == ("cibc", 59, 2025, "retail")
    assert r.pd_range == "0.04 to <0.07"
    assert r.table_title.startswith("CR9: IRB - BACK-TESTING")


def test_row_of_dashes() -> None:
    r = rows[0]  # "0.01 to <0.04 AAA - - - - - - -"
    assert r.c_weighted_pd is None and r.d_arith_pd is None and r.i_hist_default_rate is None
    assert (r.e_obligors_start, r.f_obligors_end, r.g_defaulted, r.h_new_defaulted) == (0, 0, 0, 0)


def test_normal_row() -> None:
    r = rows[1]
    assert r.c_weighted_pd == pytest.approx(0.0007)
    assert r.d_arith_pd == pytest.approx(0.0007)
    assert (r.e_obligors_start, r.f_obligors_end) == (805_824, 808_197)
    assert (r.g_defaulted, r.h_new_defaulted) == (80, 3)
    assert r.i_hist_default_rate == pytest.approx(0.0005)


def test_over_11_percent_band_with_dash_new_defaults() -> None:
    r = rows[2]
    assert r.pd_range == "Over 11%"
    assert (r.pd_low, r.pd_high) == (0.11, 1.0)
    assert (r.g_defaulted, r.h_new_defaulted) == (2_429, 0)
    assert r.c_weighted_pd == pytest.approx(0.3524)
    assert r.i_hist_default_rate == pytest.approx(0.2825)


def test_other_retail_over_11() -> None:
    r = rows[3]
    assert (r.e_obligors_start, r.f_obligors_end) == (289_904, 320_917)
    assert (r.g_defaulted, r.h_new_defaulted) == (110_149, 48_608)


def test_split_numbers_are_joined() -> None:
    # Printed on the "Other retail" total row: "4.50 7 .73 886 ,608 914 ,160 ..."
    assert join_split_numbers("4.50 7 .73 886 ,608 914 ,160".split()) == [
        "4.50",
        "7.73",
        "886,608",
        "914,160",
    ]
