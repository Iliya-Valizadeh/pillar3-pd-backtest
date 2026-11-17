"""RBC parser on a sample copied from PDF page 71 (HELOCs). Values typed from the page."""

from __future__ import annotations

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.parsers import rbc
from pillar3_pd_backtest.parsers.base import ParseError

rows = rbc.parse(fixture_text("rbc_sample.txt"))


def test_three_bands_and_default_band_dropped() -> None:
    assert [r.pd_range for r in rows] == [
        "0.00 to < 0.15",
        "0.15 to < 0.25",
        "0.25 to < 0.50",
    ]


def test_labels() -> None:
    first = rows[0]
    assert (first.bank, first.pdf_page, first.year) == ("rbc", 71, 2025)
    assert first.portfolio == "HELOCs"
    assert first.segment == "retail"
    assert first.is_aggregate is False
    assert first.source_file == "rbc_2025q4_pillar3.pdf"
    assert first.table_title.startswith("CR9: A-IRB")
    assert (first.pd_low, first.pd_high) == (0.0, 0.0015)


def test_first_row_values() -> None:
    r = rows[0]
    assert r.c_weighted_pd == pytest.approx(0.0010)
    assert r.d_arith_pd == pytest.approx(0.0010)
    assert (r.e_obligors_start, r.f_obligors_end) == (874_435, 888_583)
    assert (r.g_defaulted, r.h_new_defaulted) == (487, 5)
    assert r.i_hist_default_rate == pytest.approx(0.0005)


def test_row_of_dashes_is_zero_counts() -> None:
    r = rows[1]
    assert (r.e_obligors_start, r.f_obligors_end, r.g_defaulted, r.h_new_defaulted) == (0, 0, 0, 0)
    assert r.i_hist_default_rate == 0.0


def test_stray_dash_after_a_count_is_ignored() -> None:
    # Printed "763- 801 - - 0.00%": 763 start, 801 end, no defaults.
    r = rows[2]
    assert (r.e_obligors_start, r.f_obligors_end) == (763, 801)
    assert (r.g_defaulted, r.h_new_defaulted) == (0, 0)
    assert r.d_arith_pd == pytest.approx(0.0034)


def test_band_row_before_a_heading_is_an_error() -> None:
    text = (
        "=== PDF page 71 ===\nAs at October 31, 2025\n"
        "0.00 to < 0.15 AAA to A- 0.10% 0.10% 1 1 0 0 0.05%\n"
    )
    with pytest.raises(ParseError, match="before any portfolio"):
        rbc.parse(text)
