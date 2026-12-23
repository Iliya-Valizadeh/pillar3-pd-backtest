"""Charts and the static page, on made-up bands."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pillar3_pd_backtest import backtest as bt
from pillar3_pd_backtest import charts


def _bands() -> list[dict[str, Any]]:
    raw = []
    for portfolio in ("Insured mortgages", "QRR", "Other retail", "SME retail"):
        for pd, n, k in ((0.001, 50000, 40), (0.01, 20000, 260), (0.12, 3000, 0)):
            raw.append(
                {
                    "bank": "Bank B",
                    "year": 2025,
                    "portfolio": portfolio,
                    "pd_range": f"{pd}",
                    "d_arith_pd": pd,
                    "c_weighted_pd": pd,
                    "e_obligors_start": n,
                    "g_defaulted": k,
                    "h_new_defaulted": 0,
                    "i_hist_default_rate": pd * 0.9,
                }
            )
    raw.append(raw[0] | {"portfolio": "Empty", "e_obligors_start": 0, "g_defaulted": 0})
    return bt.band_rows(raw)


def test_plot_bank_writes_a_chart_with_a_zero_rate_band(tmp_path: Path) -> None:
    path = charts.plot_bank("Bank B", 2025, _bands(), "accounts", tmp_path / "b.png")
    assert path.stat().st_size > 10_000


def test_plot_bank_refuses_a_bank_with_no_tested_bands(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no tested bands"):
        charts.plot_bank("Bank Z", 2025, _bands(), "accounts", tmp_path / "z.png")


def test_plot_years_writes_one_chart(tmp_path: Path) -> None:
    ratios = {"retail": [0.4, 0.6, 0.9], "business": [0.1, 0.2, 0.3]}
    path = charts.plot_years((2021, 2022, 2023), ratios, tmp_path / "years.png")
    assert path.stat().st_size > 10_000


def test_chart_name_is_a_safe_file_name() -> None:
    assert charts.chart_name("National Bank") == "cr9_national_bank.png"
    assert charts.chart_name("Scotiabank (BNS)") == "cr9_scotiabank__bns.png"


def test_page_lists_banks_alphabetically_and_gives_the_chance_count() -> None:
    bands = _bands()
    total = bt.overall(bands, 2025)
    per_bank = [
        {
            "bank": name,
            "unit": "accounts",
            "bands": 3,
            "green": 3,
            "amber": 0,
            "red": 0,
            "expected": 0.12,
            "chart": charts.chart_name(name),
        }
        for name in ("Zeta Bank", "Alpha Bank")
    ]
    page = charts.page_html(total, per_bank)
    assert page.index("<h2>Alpha Bank</h2>") < page.index("<h2>Zeta Bank</h2>")
    assert f"Across all {total['bands_tested']} retail bands tested" in page
    assert "does not\nrank them" in page or "does not rank them" in page
    for word in ("best", "worst", "rank 1", "proves"):
        assert word not in page.lower().replace("does not rank them", "")


def test_page_gives_the_shared_shock_count_when_the_summary_has_one() -> None:
    total = bt.overall(_bands(), 2025)
    assert "shared shock" not in charts.page_html(total, [])
    page = charts.page_html(total | {"expected_amber_or_red_basel_rho": 46.3}, [])
    assert "about 46.3 would show up" in page
