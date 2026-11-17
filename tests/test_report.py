"""`make eval` end to end on a tiny made-up bands.csv and sources.json."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from pillar3_pd_backtest import report

FIELDS = [
    "bank", "source_file", "pdf_page", "table_title", "year", "portfolio", "segment",
    "pd_range", "c_weighted_pd", "d_arith_pd", "e_obligors_start", "f_obligors_end",
    "g_defaulted", "h_new_defaulted", "i_hist_default_rate", "is_aggregate", "note",
]  # fmt: skip


def _write(root: Path) -> None:
    reports = root / "reports"
    reports.mkdir()
    rows = []
    for bank in ("rbc", "nbc"):
        for year in (2024, 2025) if bank == "nbc" else (2025,):
            for pd, n, g in (("0.001", 40000, 30), ("0.02", 9000, 260), ("0.15", 800, 100)):
                rows.append(
                    {
                        "bank": bank, "source_file": f"{bank}.pdf", "pdf_page": 41,
                        "table_title": "CR9", "year": year, "portfolio": "Other retail",
                        "segment": "retail", "pd_range": pd, "c_weighted_pd": pd,
                        "d_arith_pd": pd, "e_obligors_start": n, "f_obligors_end": n,
                        "g_defaulted": g, "h_new_defaulted": 2, "i_hist_default_rate": "",
                        "is_aggregate": "False", "note": "",
                    }
                )  # fmt: skip
    rows.append(rows[0] | {"segment": "wholesale", "portfolio": "Corporate"})
    rows.append(rows[0] | {"portfolio": "All retail", "is_aggregate": "True"})
    with (reports / "bands.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    sources = {"rbc": {"obligor_unit": "borrowers"}, "nbc": {"obligor_unit": "accounts"}}
    (reports / "sources.json").write_text(json.dumps(sources), encoding="utf-8")


def test_run_writes_reports_charts_and_page(tmp_path: Path) -> None:
    _write(tmp_path)
    assert report.main(["--root", str(tmp_path)]) == 0
    summary = json.loads((tmp_path / "reports" / "backtest_summary.json").read_text("utf-8"))
    years = {o["year"]: o for o in summary["overall"]}
    assert years[2025]["bands_tested"] == 6 and years[2024]["bands_tested"] == 3
    assert years[2025]["banks"] == ["National Bank", "RBC"]
    assert years[2025]["portfolios"] == 2
    assert 0 <= years[2025]["portfolios_fewer_defaults_than_pd"] <= 2
    by_bank = {(b["bank"], b["year"]): b for b in summary["by_bank"]}
    assert (
        by_bank[("RBC", 2025)]["green"]
        + by_bank[("RBC", 2025)]["amber"]
        + by_bank[("RBC", 2025)]["red"]
        == 3
    )
    with (tmp_path / "reports" / "backtest_bands.csv").open(encoding="utf-8") as f:
        bands = list(csv.DictReader(f))
    assert len(bands) == 9  # wholesale and aggregate rows left out
    assert {b["source_file"] for b in bands} == {"rbc.pdf", "nbc.pdf"}
    assert (tmp_path / "docs" / "img" / "cr9_rbc.png").exists()
    page = (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert "Unit: borrowers" in page and "Unit: accounts" in page
    assert (tmp_path / "site" / "img" / "cr9_national_bank.png").exists()
