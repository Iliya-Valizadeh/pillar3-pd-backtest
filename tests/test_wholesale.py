"""Tests for the company, bank and government bands."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from pillar3_pd_backtest import report as rp
from pillar3_pd_backtest import wholesale as w

REPORTS = rp.ROOT / "reports"


def test_groups_come_from_the_printed_names() -> None:
    assert w.group_of("Corporates - Specialised Lending") == "companies"
    assert w.group_of("Financial institutions") == "banks"
    assert w.group_of("Sovereign") == "governments"
    with pytest.raises(ValueError, match="unknown wholesale portfolio"):
        w.group_of("Retail SME")


def test_basel_correlation_has_the_published_ends() -> None:
    assert w.basel_rho(1e-9) == pytest.approx(0.24, abs=1e-6)
    assert w.basel_rho(1.0) == pytest.approx(0.12, abs=1e-6)


def test_upper_limit_with_no_defaults_is_the_known_formula() -> None:
    assert w.highest_rate_not_ruled_out(0, 300) == pytest.approx(1 - 0.05 ** (1 / 300))
    assert w.highest_rate_not_ruled_out(5, 5) == 1.0


def test_committed_files_come_from_the_committed_table(tmp_path: Path) -> None:
    (tmp_path / "reports").mkdir()
    shutil.copy(REPORTS / "bands.csv", tmp_path / "reports" / "bands.csv")
    w.run(tmp_path)
    for name in ("wholesale_bands.csv", "wholesale_summary.json"):
        new = (tmp_path / "reports" / name).read_text(encoding="utf-8")
        assert new == (REPORTS / name).read_text(encoding="utf-8")


def test_groups_add_up_and_retail_is_not_in_here() -> None:
    s = json.loads((REPORTS / "wholesale_summary.json").read_text(encoding="utf-8"))["2025"]
    for key in ("bands_tested", "defaults", "borrowers", "green", "red"):
        assert s["all"][key] == sum(s[g][key] for g in w.GROUPS)
    assert not any("mortgage" in p["portfolio"].lower() for p in s["by_portfolio"])


def test_one_bank_alone_has_no_left_out_range() -> None:
    band = {
        "year": 2025,
        "bank": "A",
        "colour": "green",
        "defaults_main": 1,
        "defaults_all": 2,
        "expected_defaults": 4.0,
    }
    out = w.without_each_bank([band], 2025)
    assert out["defaults_over_predicted"] == 0.25
    assert out["defaults_over_predicted_with_new_defaults"] == 0.5
    assert out["lowest_with_a_bank_left_out"] is None
