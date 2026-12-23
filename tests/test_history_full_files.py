"""Fiscal 2021 to 2024 against the pages: hand counts, printed totals and repeated years.

These tests read `data/interim/`, which is not in git, so they skip where it is missing
(CI). Run `make history` first to make the files.
"""

from __future__ import annotations

import collections
import re

import pytest

from pillar3_pd_backtest.history import EXPECTED_BANDS, HISTORY, YearSource, interim_path
from pillar3_pd_backtest.history import read_source as _read
from pillar3_pd_backtest.parsers import PARSERS, Band
from pillar3_pd_backtest.parsers.base import number_tokens, to_int
from pillar3_pd_backtest.sources import INTERIM_DIR

IDS = [f"{s.bank}-{s.year}" for s in HISTORY]
# The printed total row does not equal the sum of the printed bands. Checked on the page.
# TD says in a footnote that a borrower can sit in more than one band. RBC gives no reason.
TOTALS_THAT_DO_NOT_ADD_UP = {
    ("rbc", 2023, "Sovereigns"),
    ("rbc", 2023, "Corporates"),
    ("td", 2022, "Corporate - Canada"),
    ("td", 2022, "Corporate - U.S."),
    ("td", 2022, "Bank"),
    ("td", 2023, "Corporate - Canada"),
    ("td", 2023, "Corporate - U.S."),
    ("td", 2023, "Sovereign"),
    ("td", 2023, "Bank"),
}


def read_source(source: YearSource) -> list[Band]:
    if not interim_path(source).exists():
        pytest.skip(f"{interim_path(source).name} is missing")
    return _read(source)


@pytest.mark.parametrize("source", HISTORY, ids=IDS)
def test_band_counts_match_the_hand_counts(source: YearSource) -> None:
    rows = [r for r in read_source(source) if r.year == source.year]
    retail = sum(r.segment == "retail" for r in rows)
    assert (retail, len(rows) - retail) == EXPECTED_BANDS[source.bank, source.year]
    per_block = collections.Counter((r.pdf_page, r.segment, r.portfolio) for r in rows)
    assert set(per_block.values()) == {7}


def _squeeze(text: str) -> str:
    """No spaces and one kind of dash: CIBC's 2023 totals come out as '45,4 27'."""
    return re.sub(r"[–−—]", "-", "".join(text.split()))


@pytest.mark.parametrize(
    "source",
    [s for s in HISTORY if s.bank in ("rbc", "td", "cibc")],
    ids=[i for i in IDS if i[:3] in ("rbc", "td-", "cib")],
)
def test_bands_add_up_to_the_printed_totals(source: YearSource) -> None:
    rows = [r for r in read_source(source) if r.year == source.year]
    lines = interim_path(source).read_text(encoding="utf-8").splitlines()
    squeezed = {_squeeze(ln) for ln in lines}
    blocks: dict[tuple[int, str], list[Band]] = {}
    for r in rows:
        blocks.setdefault((r.pdf_page, r.portfolio), []).append(r)
    failed = set()
    for i, ((_, portfolio), bands) in enumerate(blocks.items()):
        sums = [
            sum(getattr(b, name) for b in bands)
            for name in ("e_obligors_start", "f_obligors_end", "g_defaulted", "h_new_defaulted")
        ]
        if source.bank == "rbc":  # its totals include the obligors already in default
            sums = [a + b for a, b in zip(sums, _default_row_counts(lines, i), strict=True)]
        want = "".join(f"{v:,}" if v else "-" for v in sums)
        if not any(want in ln for ln in squeezed):
            failed.add((source.bank, source.year, portfolio))
    assert failed == {k for k in TOTALS_THAT_DO_NOT_ADD_UP if k[:2] == (source.bank, source.year)}


def _default_row_counts(lines: list[str], index: int) -> list[int]:
    """The counts e to h of the index-th '100.00 (default)' row."""
    row = [ln for ln in lines if ln.startswith("100.00 (default)")][index]
    tokens = number_tokens(row.removeprefix("100.00 (default)"))[2:6]
    return [to_int(t) for t in tokens] + [0] * (4 - len(tokens))


def test_national_bank_repeats_each_year_without_changes() -> None:
    """The unit in the footnote changes between the two copies. The counts do not."""
    own: dict[int, list[Band]] = {}
    again: dict[int, list[Band]] = {}
    for source in HISTORY:
        if source.bank == "nbc":
            for r in read_source(source):
                (own if r.year == source.year else again).setdefault(r.year, []).append(r)
    path = INTERIM_DIR / "nbc_cr9_pages.txt"
    if not path.exists():
        pytest.skip(f"{path.name} is missing")
    for r in PARSERS["nbc"](path.read_text(encoding="utf-8")):
        if r.year == 2024:
            again.setdefault(2024, []).append(r)

    def values(r: Band) -> tuple[object, ...]:
        counts = (r.e_obligors_start, r.f_obligors_end, r.g_defaulted, r.h_new_defaulted)
        return (r.portfolio, r.pd_low, r.d_arith_pd or 0.0, *counts)

    for year in (2021, 2022, 2023, 2024):
        assert [values(r) for r in own[year]] == [values(r) for r in again[year]]
