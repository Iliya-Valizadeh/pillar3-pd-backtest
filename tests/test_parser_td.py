"""TD parser on samples copied from PDF pages 89 (retail) and 88 (non-retail)."""

from __future__ import annotations

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.parsers import td

retail = td.parse(fixture_text("td_sample.txt"))
wholesale = td.parse(fixture_text("td_wholesale_sample.txt"))


def test_retail_rows_and_labels() -> None:
    assert [r.pd_range for r in retail] == ["0.00 to <0.15", "0.15 to <0.25", "0.25 to <0.50"]
    first = retail[0]
    assert first.portfolio == "Canada Insured"  # printed "Canada Insured2": 2 is a footnote
    assert (first.bank, first.pdf_page, first.year, first.segment) == ("td", 89, 2025, "retail")
    assert first.table_title.endswith("Retail (CR9)")


def test_retail_values_with_a_dash_count() -> None:
    r = retail[0]
    assert r.c_weighted_pd == pytest.approx(0.0007)
    assert r.d_arith_pd == pytest.approx(0.0004)
    assert (r.e_obligors_start, r.f_obligors_end) == (256_440, 232_297)
    assert (r.g_defaulted, r.h_new_defaulted) == (115, 0)
    assert r.i_hist_default_rate == pytest.approx(0.0004)


def test_retail_row_with_new_defaults() -> None:
    r = retail[2]
    assert (r.e_obligors_start, r.g_defaulted, r.h_new_defaulted) == (33_382, 115, 1)
    assert r.i_hist_default_rate == pytest.approx(0.0031)


def test_split_pd_range_row_in_wholesale() -> None:
    last = wholesale[-1]
    assert last.pd_range == "10.00 to <100.00"
    assert last.portfolio == "Bank"
    assert last.segment == "wholesale"
    assert last.pd_high == 1.0
    # Printed "and below - - - 2 - - -": c, d and i are not given, e is zero, f is 2.
    assert last.c_weighted_pd is None and last.d_arith_pd is None
    assert (last.e_obligors_start, last.f_obligors_end) == (0, 2)
    assert last.i_hist_default_rate is None


def test_wholesale_first_row() -> None:
    r = wholesale[0]
    assert (r.e_obligors_start, r.f_obligors_end, r.g_defaulted) == (414, 420, 0)
    assert r.d_arith_pd == pytest.approx(0.0006)
