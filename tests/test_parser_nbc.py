"""National Bank parser on a sample copied from PDF page 41."""

from __future__ import annotations

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.parsers import nbc

rows = nbc.parse(fixture_text("nbc_sample.txt"))


def test_name_is_built_from_the_first_two_rows() -> None:
    assert {r.portfolio for r in rows} == {"Residential Mortgages – insured"}
    assert len(rows) == 3


def test_labels() -> None:
    r = rows[0]
    assert (r.bank, r.pdf_page, r.year, r.segment) == ("nbc", 41, 2025, "retail")
    assert r.pd_range == "0.00 to < 0.15"
    assert r.source_file == "nbc_2025q4_regcap.pdf"


def test_values_with_unicode_minus_as_zero() -> None:
    r = rows[0]
    assert r.c_weighted_pd == pytest.approx(0.0008)
    assert r.d_arith_pd == pytest.approx(0.0008)
    assert (r.e_obligors_start, r.f_obligors_end) == (43_669, 40_988)
    assert (r.g_defaulted, r.h_new_defaulted) == (27, 0)
    assert r.i_hist_default_rate == pytest.approx(0.0006)


def test_second_and_third_rows() -> None:
    assert (rows[1].e_obligors_start, rows[1].g_defaulted) == (10_644, 15)
    assert rows[1].d_arith_pd == pytest.approx(0.0020)
    assert (rows[2].f_obligors_end, rows[2].g_defaulted) == (10_472, 20)
    assert rows[2].i_hist_default_rate == pytest.approx(0.0017)


def test_year_comes_from_the_page() -> None:
    text = fixture_text("nbc_sample.txt").replace("Q4 2025", "Q4 2024")
    assert {r.year for r in nbc.parse(text)} == {2024}
