"""dedouble must undo doubled lines and leave real repeated digits alone."""

from __future__ import annotations

from pathlib import Path

import pytest

from pillar3_pd_backtest.extract import dedouble, dedouble_text, extract_bank


def test_a_doubled_line_is_undone() -> None:
    assert dedouble("IIRRBB") == "IRB"
    assert dedouble("BBaacckktteessttiinngg") == "Backtesting"


def test_doubled_spaces_and_digits() -> None:
    assert dedouble("CCaannaaddaa  8888") == "Canada 88"
    assert dedouble("1100..0000  ttoo  <<00..1155") == "10.00 to <0.15"


def test_a_real_88_stays_88_when_the_line_is_not_doubled() -> None:
    assert dedouble("Page 88") == "Page 88"
    assert dedouble("88") == "88"
    assert dedouble("1100") == "1100"
    assert dedouble("Total 88 88") == "Total 88 88"


def test_a_line_with_one_odd_pair_is_not_changed() -> None:
    assert dedouble("IIRRBA") == "IIRRBA"
    assert dedouble("IIRRB") == "IIRRB"  # odd length


def test_dedouble_text_works_line_by_line() -> None:
    assert dedouble_text("IIRRBB\nPage 88\nTTDD") == "IRB\nPage 88\nTD"


def test_extract_bank_keeps_an_existing_file(tmp_path: Path) -> None:
    out = tmp_path / "rbc_cr9_pages.txt"
    out.write_text("kept", encoding="utf-8")
    assert extract_bank("rbc", raw_dir=tmp_path, interim_dir=tmp_path) == out
    assert out.read_text(encoding="utf-8") == "kept"


def test_extract_bank_without_pdf_or_text_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        extract_bank("rbc", raw_dir=tmp_path, interim_dir=tmp_path)
    out = tmp_path / "rbc_cr9_pages.txt"
    out.write_text("kept", encoding="utf-8")
    with pytest.raises(FileNotFoundError):  # --refresh needs the PDF
        extract_bank("rbc", raw_dir=tmp_path, interim_dir=tmp_path, refresh=True)
