"""Layouts of fiscal 2021 to 2024 that differ from 2025, on short samples copied from the pages.

Values are typed from the page. The full pages are tested in test_history_full_files.py.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from conftest import fixture_text

from pillar3_pd_backtest.history import EXPECTED_BANDS, HISTORY, build, count_repeats
from pillar3_pd_backtest.parsers import PARSERS, Band
from pillar3_pd_backtest.parsers.base import ParseError


def sample(name: str) -> list[Band]:
    return PARSERS[name.split("_")[0]](fixture_text(f"{name}_sample.txt"))


def key(b: Band) -> tuple[object, ...]:
    counts = (b.e_obligors_start, b.f_obligors_end, b.g_defaulted, b.h_new_defaulted)
    return (b.portfolio, round(b.pd_low, 4), b.d_arith_pd, *counts)


def test_rbc_2021_has_no_percent_signs_and_a_dash_for_a_missing_pd() -> None:
    rows = sample("rbc_2021")
    assert [r.year for r in rows] == [2021] * 7  # default row and total row dropped
    assert key(rows[0]) == ("Sovereigns", 0.0, pytest.approx(0.0006), 1515, 1553, 1, 0)
    assert key(rows[3]) == ("Sovereigns", 0.005, None, 151, 0, 0, 0)
    assert rows[5].d_arith_pd == pytest.approx(0.0463)


def test_td_2021_reads_na_and_the_portfolio_in_the_heading() -> None:
    rows = sample("td_2021")
    business = [r for r in rows if r.segment == "wholesale"]
    retail = [r for r in rows if r.segment == "retail"]
    assert key(business[1])[1:] == (0.0015, None, 0, 0, 0, 0)
    assert key(business[2])[1:] == (0.0025, pytest.approx(0.0029), 183, 179, 0, 0)
    assert business[3].portfolio == "Sovereign"
    assert len(retail) == 2 and "Insured" in retail[0].portfolio
    assert key(retail[0])[1:] == (0.0, pytest.approx(0.0005), 361_679, 340_911, 137, 0)


def test_bns_2021_header_text_stays_out_of_the_portfolio_name() -> None:
    rows = sample("bns_2021")
    assert {r.portfolio for r in rows} == {
        "Retail - insured exposures secured by residential real estate"
    }
    assert key(rows[1])[1:] == (0.0015, pytest.approx(0.0018), 133_989, 119_891, 143, 0)
    assert rows[2].e_obligors_start == 0 and rows[2].f_obligors_end == 3756


def test_bns_2023_prints_the_weighted_pd_as_a_share() -> None:
    rows = sample("bns_2023")
    assert rows[0].year == 2023  # the line reads "Q4 2023 R evised Basel III"
    cards = rows[-1]
    assert key(cards)[1:] == (0.0015, 0.0, 1_997_322, 0, 0, 0)


def test_cibc_2023_bands_differ_between_portfolios() -> None:
    rows = sample("cibc_2023")
    assert key(rows[0]) == ("Corporate", 0.0001, pytest.approx(0.0003), 69, 0, 0, 0)
    assert key(rows[1]) == ("Corporate", 0.0004, pytest.approx(0.0006), 741, 885, 0, 0)
    assert key(rows[2]) == ("Sovereign", 0.0001, pytest.approx(0.0002), 621, 197, 0, 0)


def test_nbc_2021_keeps_rows_of_dashes() -> None:
    rows = sample("nbc_2021")
    assert [key(r)[2:] for r in rows] == [
        (pytest.approx(0.0002), 610, 628, 0, 0),
        (None, 0, 0, 0, 0),
        (None, 0, 0, 0, 0),
        (pytest.approx(0.0007), 62, 67, 0, 0),
    ]


def test_a_row_with_a_missing_number_is_an_error() -> None:
    text = fixture_text("nbc_2021_sample.txt").replace("610 628 − − −", "610 628 − −")
    with pytest.raises(ParseError):
        PARSERS["nbc"](text)


def test_every_report_is_listed_once_and_has_a_hand_count() -> None:
    assert {(s.bank, s.year) for s in HISTORY} == set(EXPECTED_BANDS)
    assert len({s.url for s in HISTORY}) == len(HISTORY) == 20


def test_repeats_are_counted_and_must_line_up() -> None:
    rows = sample("nbc_2021")
    assert count_repeats(rows, rows) == {"rows_printed_twice": 4, "rows_that_differ": 0}
    changed = [replace(rows[0], g_defaulted=1), *rows[1:]]
    assert count_repeats(rows, changed)["rows_that_differ"] == 1
    with pytest.raises(ValueError, match="same bands"):
        count_repeats(rows, rows[::-1])


def test_build_writes_only_the_reports_own_year(
    tmp_path: object, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pathlib import Path

    from pillar3_pd_backtest import history

    out = Path(str(tmp_path))
    source = next(s for s in HISTORY if (s.bank, s.year) == ("nbc", 2021))
    monkeypatch.setattr(history, "HISTORY", (source,))
    (out / "nbc_2021_cr9_pages.txt").write_text(
        fixture_text("nbc_2021_sample.txt"), encoding="utf-8"
    )
    rows = build(raw_dir=out, interim_dir=out, reports_dir=out)
    assert len(rows) == 4
    assert (out / "history_bands.csv").read_text(encoding="utf-8").count("\n") == 5
    assert '"sha256": null' in (out / "history_sources.json").read_text(encoding="utf-8")
