"""Each validation rule must trigger, and the error must say where."""

from __future__ import annotations

from dataclasses import replace

import pytest

from pillar3_pd_backtest.parsers.base import (
    KNOWN_ANOMALIES,
    Band,
    ParseError,
    ValidationError,
    pd_bounds,
    read_pct_row,
    split_counts,
    to_fraction,
    to_int,
    validate_bands,
)


def band(**changes: object) -> Band:
    base = Band(
        bank="xbank",
        source_file="x.pdf",
        pdf_page=7,
        table_title="CR9",
        year=2025,
        portfolio="Other retail",
        segment="retail",
        pd_range="0.00 to <0.15",
        pd_low=0.0,
        pd_high=0.0015,
        c_weighted_pd=0.001,
        d_arith_pd=0.001,
        e_obligors_start=1000,
        f_obligors_end=1000,
        g_defaulted=10,
        h_new_defaulted=2,
        i_hist_default_rate=0.001,
    )
    return replace(base, **changes)  # type: ignore[arg-type]


def test_a_good_row_passes() -> None:
    assert validate_bands([band()]) == [band()]


@pytest.mark.parametrize(
    ("changes", "rule"),
    [
        ({"h_new_defaulted": 11}, "h <= g"),
        ({"h_new_defaulted": -1}, "h <= g"),
        ({"g_defaulted": 1500, "h_new_defaulted": 0}, "g - h <= e"),
        ({"c_weighted_pd": 1.5}, "0 <= c <= 1"),
        ({"d_arith_pd": -0.1}, "0 <= d <= 1"),
        ({"i_hist_default_rate": 2.0}, "column i"),
        ({"pd_low": 0.2, "pd_high": 0.1}, "empty"),
    ],
)
def test_row_rules(changes: dict[str, object], rule: str) -> None:
    with pytest.raises(ValidationError) as err:
        validate_bands([band(**changes)])
    message = str(err.value)
    assert "xbank" in message and "page 7" in message and "0.00 to <0.15" in message
    assert rule in message


def test_none_for_c_and_d_is_allowed() -> None:
    validate_bands([band(c_weighted_pd=None, d_arith_pd=None)])


def test_overlapping_bands_fail() -> None:
    first = band()
    second = band(pd_range="0.10 to <0.25", pd_low=0.001, pd_high=0.0025)
    with pytest.raises(ValidationError, match="increase and not overlap"):
        validate_bands([first, second])


def test_bands_out_of_order_fail() -> None:
    first = band(pd_range="0.15 to <0.25", pd_low=0.0015, pd_high=0.0025)
    second = band()
    with pytest.raises(ValidationError, match="increase and not overlap"):
        validate_bands([first, second])


def test_touching_bands_pass_and_other_portfolios_start_again() -> None:
    rows = [
        band(),
        band(pd_range="0.15 to <0.25", pd_low=0.0015, pd_high=0.0025),
        band(portfolio="SME"),
    ]
    assert len(validate_bands(rows)) == 3


def test_known_anomaly_is_kept_and_noted() -> None:
    (bank, year, page, portfolio, pd_range, _rule), reason = next(iter(KNOWN_ANOMALIES.items()))
    odd = band(
        bank=bank,
        year=year,
        pdf_page=page,
        portfolio=portfolio,
        pd_range=pd_range,
        e_obligors_start=0,
        g_defaulted=2,
        h_new_defaulted=1,
    )
    (out,) = validate_bands([odd])
    assert out.note == reason
    with pytest.raises(ValidationError):  # same numbers on any other row still fail
        validate_bands([replace(odd, pdf_page=page + 1)])


def test_number_reading() -> None:
    assert to_int("1,234") == 1234
    assert to_int("−") == 0 and to_int("–") == 0 and to_int("-") == 0
    assert to_fraction("0.07%") == 0.0007
    assert to_fraction("-") is None
    with pytest.raises(ParseError):
        to_int("12a")
    with pytest.raises(ParseError):
        to_fraction("abc")


def test_pd_bounds() -> None:
    assert pd_bounds("10.00 to <100.00") == (0.10, 1.0)
    assert pd_bounds("0.00 to < 0.15") == (0.0, 0.0015)
    assert pd_bounds("Over 11%") == (0.11, 1.0)
    with pytest.raises(ParseError):
        pd_bounds("nonsense")


def test_wrong_column_count_is_an_error() -> None:
    with pytest.raises(ParseError, match="4 count columns"):
        split_counts(["1", "2", "3", "0.5%"])
    with pytest.raises(ParseError):
        split_counts([])
    assert split_counts(["-", "-", "-", "0.43%"]) == (["-"] * 4, "0.43%")
    assert read_pct_row("not a band row") is None
