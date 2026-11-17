"""Band counts against the hand counts written in each parser module.

These tests read `data/interim/`, which is not in git, so they skip where it is missing
(CI). Run `make data` first to make the files.
"""

from __future__ import annotations

import collections
import importlib
from pathlib import Path

import pytest

from pillar3_pd_backtest.parsers import PARSERS
from pillar3_pd_backtest.sources import BANKS, INTERIM_DIR


def _text(bank: str) -> str:
    path: Path = INTERIM_DIR / f"{bank}_cr9_pages.txt"
    if not path.exists():
        pytest.skip(f"{path.name} is missing")
    return path.read_text(encoding="utf-8")


@pytest.mark.parametrize("bank", BANKS)
def test_band_counts_match_the_hand_counts(bank: str) -> None:
    module = importlib.import_module(f"pillar3_pd_backtest.parsers.{bank}")
    rows = PARSERS[bank](_text(bank))
    retail = [r for r in rows if r.segment == "retail"]
    wholesale = [r for r in rows if r.segment == "wholesale"]
    assert len(retail) == module.EXPECTED_RETAIL_BANDS
    assert len(wholesale) == module.EXPECTED_WHOLESALE_BANDS
    by_portfolio = collections.Counter((r.year, r.portfolio) for r in retail)
    assert dict(by_portfolio) == module.EXPECTED_RETAIL_BY_PORTFOLIO


@pytest.mark.parametrize("bank", BANKS)
def test_retail_rows_are_complete_and_have_no_default_band(bank: str) -> None:
    rows = [r for r in PARSERS[bank](_text(bank)) if r.segment == "retail"]
    for r in rows:
        if bank != "cibc":  # CIBC prints a dash for c and d in empty bands
            assert r.c_weighted_pd is not None and r.d_arith_pd is not None
        assert r.pd_low < 1.0
        assert "default" not in r.pd_range


def test_years() -> None:
    assert {r.year for r in PARSERS["nbc"](_text("nbc"))} == {2024, 2025}
    assert {r.year for r in PARSERS["rbc"](_text("rbc"))} == {2025}
