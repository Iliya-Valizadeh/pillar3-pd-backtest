"""BMO's parser and its own five-year test (decision 0004)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from pillar3_pd_backtest import bmo
from pillar3_pd_backtest import report as rp
from pillar3_pd_backtest.parsers.base import ParseError

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = (Path(__file__).parent / "fixtures" / "bmo_cr9_sample.txt").read_text(encoding="utf-8")


def test_a_retail_row_and_a_business_row_match_the_page() -> None:
    rows, totals = bmo.parse(SAMPLE, "sample.pdf")
    assert len(rows) == 5 + 14 and len(totals) == 2
    high = rows[4]
    assert (high.year, high.pdf_page, high.segment) == (2025, 95, "retail")
    assert high.portfolio == "Residential mortgages and HELOCs"
    assert (high.pd_low, high.pd_high) == (0.07, 0.9999)
    assert (high.c_weighted_pd, high.d_arith_pd) == (0.2208, 0.2147)
    counts = (high.e_obligors_start, high.f_obligors_end, high.g_defaulted, high.h_new_defaulted)
    assert counts == (8332, 8267, 1663, 7)
    assert high.i_hist_default_rate == 0.1848
    company = rows[11]
    assert (company.portfolio, company.segment) == ("Corporate", "wholesale")
    assert (company.pd_range, company.d_arith_pd) == (">0.32 to ≤ 0.54", 0.0032)
    assert (company.e_obligors_start, company.g_defaulted) == (10126, 21)


def test_the_first_band_starts_at_zero() -> None:
    assert bmo.pd_bounds("≤ 0.05") == (0.0, 0.0005)
    assert bmo.pd_bounds(">18.23 to < 100.00") == (0.1823, 1.0)


def test_printed_totals_are_checked() -> None:
    rows, totals = bmo.parse(SAMPLE, "sample.pdf")
    assert bmo.check_totals(rows, totals) == []
    wrong, wrong_totals = bmo.parse(SAMPLE.replace("192,129", "192,130"), "sample.pdf")
    found = bmo.check_totals(wrong, wrong_totals)
    assert [w["name"] for w in found] == ["Residential mortgages and HELOCs"]
    assert found[0]["added"][0] == found[0]["counts"][0] + 1


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("Q4 2025", "2025", "no year"),
        ("> 0.05 to 0.20", "0.05 - 0.20", "cannot read"),
        ("20 1 0.02 %", "20 0.02 %", "expected 5 numbers"),
    ],
)
def test_a_line_that_cannot_be_read_stops_the_run(old: str, new: str, message: str) -> None:
    with pytest.raises(ParseError, match=message):
        bmo.parse(SAMPLE.replace(old, new), "sample.pdf")


def test_a_missing_band_stops_the_run() -> None:
    lines = [ln for ln in SAMPLE.split("\n") if not ln.startswith("Medium")]
    with pytest.raises(ParseError, match="4 bands"):
        bmo.parse("\n".join(lines), "sample.pdf")


def test_the_pages_are_read_once_and_kept(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[Path] = []

    def pages(path: Path, numbers: tuple[int, ...]) -> str:
        calls.append(path)
        return SAMPLE

    monkeypatch.setattr(bmo, "extract_pages", pages)
    for _ in range(2):
        rows, _totals = bmo.read_year(2025, raw_dir=tmp_path, interim_dir=tmp_path / "text")
        assert len(rows) == 19
    assert [p.name for p in calls] == ["SuppRegCapitalDisclosure_Q425.pdf"]


def test_reports_are_built_from_the_pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "reports").mkdir()
    (tmp_path / "docs" / "img").mkdir(parents=True)
    text = tmp_path / "text"
    text.mkdir()
    for year in bmo.PAGES:
        page = SAMPLE.replace("Q4 2025", f"Q4 {year}")
        if year in (2022, 2023):  # these reports print the year before as well
            before = SAMPLE.replace("Q4 2025", f"Q4 {year - 1}")
            page += before.replace("page 95", "page 97").replace("page 96", "page 98")
        (text / f"bmo_{year}_cr9_pages.txt").write_text(page, encoding="utf-8")
    shutil.copy(ROOT / "reports" / "multiyear_summary.json", tmp_path / "reports")
    summary = bmo.run(tmp_path, raw_dir=tmp_path, interim_dir=text)
    sources = summary["sources"]
    assert (sources["bands"], sources["retail_bands"]) == (95, 25)
    assert sources["years_printed_twice"]["2021"] == {
        "rows_printed_twice": 19,
        "rows_that_differ": 0,
    }
    assert sources["reports"][0]["sha256"] is None
    companies = summary["business"]["by_series"][0]
    assert companies["defaults"] == 5 * (373 - 7)
    assert (tmp_path / "docs" / "img" / "bmo_defaults_by_year.png").exists()


def test_the_committed_result_comes_from_the_committed_bands(tmp_path: Path) -> None:
    (tmp_path / "reports").mkdir()
    for name in ("bmo_bands.csv", "multiyear_summary.json"):
        shutil.copy(ROOT / "reports" / name, tmp_path / "reports")
    made = json.loads(json.dumps(rp._round(bmo.analyse(tmp_path))))
    saved = json.loads((ROOT / "reports" / "bmo_summary.json").read_text(encoding="utf-8"))
    for label in ("retail", "business"):  # random draws can differ a little between machines
        a, b = (x[label]["pooled"].pop("chance_with_shared_shock") for x in (made, saved))
        for name in a:
            assert a[name] == pytest.approx(b[name], rel=0.02, abs=1.0)
    assert made == {key: saved[key] for key in made}
    pooled = "bmo_pooled.csv"
    assert (tmp_path / "reports" / pooled).read_bytes() == (ROOT / "reports" / pooled).read_bytes()


def test_the_command_prints_the_counts(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    saved = json.loads((ROOT / "reports" / "bmo_summary.json").read_text(encoding="utf-8"))
    monkeypatch.setattr(bmo, "run", lambda root: saved)
    assert bmo.main([]) == 0
    assert "business Corporate 1277" in capsys.readouterr().out
