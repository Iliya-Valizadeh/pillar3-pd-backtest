"""Scotiabank parser on a sample copied from PDF page 65."""

from __future__ import annotations

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.parsers import bns
from pillar3_pd_backtest.parsers.base import join_name

rows = bns.parse(fixture_text("bns_sample.txt"))
INSURED = "Retail - insured exposures secured by residential real estate"
UNINSURED = "Retail - uninsured exposures secured by residential real estate"


def test_names_are_joined_from_split_lines() -> None:
    assert [r.portfolio for r in rows] == [INSURED] * 3 + [UNINSURED]


def test_labels() -> None:
    r = rows[0]
    assert (r.bank, r.pdf_page, r.year, r.segment) == ("bns", 65, 2025, "retail")
    assert r.source_file == "bns_2025q4_suppreg.pdf"


def test_values() -> None:
    r = rows[0]
    assert r.pd_range == "0.00 to <0.15"
    assert r.c_weighted_pd == pytest.approx(0.0005)
    assert r.d_arith_pd == pytest.approx(0.0005)
    assert (r.e_obligors_start, r.f_obligors_end) == (168_052, 156_776)
    assert (r.g_defaulted, r.h_new_defaulted) == (84, 0)
    assert r.i_hist_default_rate == pytest.approx(0.0004)


def test_dash_pair_is_zero() -> None:
    r = rows[2]  # printed "2,117 1,812 - -"
    assert (r.e_obligors_start, r.f_obligors_end) == (2_117, 1_812)
    assert (r.g_defaulted, r.h_new_defaulted) == (0, 0)


def test_uninsured_first_row() -> None:
    r = rows[3]
    assert (r.e_obligors_start, r.f_obligors_end) == (737_236, 938_370)
    assert (r.g_defaulted, r.h_new_defaulted) == (193, 28)
    assert r.d_arith_pd == pytest.approx(0.0007)


def test_glued_hyphen_in_a_name() -> None:
    assert join_name(["Corporate-", "Specialized", "Lending"]) == "Corporate-Specialized Lending"
    assert join_name(["Corporate -", "Other(9)"]) == "Corporate - Other"
