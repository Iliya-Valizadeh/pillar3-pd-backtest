"""dedouble must undo doubled lines and leave real repeated digits alone."""

from __future__ import annotations

from pathlib import Path

import pytest

from pillar3_pd_backtest.extract import dedouble, dedouble_text, extract_bank


def test_a_doubled_line_is_undone() -> None:
    assert dedouble("IIRRBB") == "IRB"
    assert dedouble("IIRRBB –– BBaacckktteessttiinngg") == "IRB – Backtesting"


def test_doubled_numbers_with_single_spaces() -> None:
    # As pdfplumber returns TD's row: characters doubled, gaps single.
    assert (
        dedouble("1100 0000..0000 ttoo <<00..1155 %% 7777,,335533") == "10 00.00 to <0.15 % 77,353"
    )
    assert dedouble("88 TToottaall 11..5599") == "8 Total 1.59"


def test_a_real_88_stays_88_when_the_line_is_not_doubled() -> None:
    assert dedouble("Page 88") == "Page 88"
    assert dedouble("88") == "88"
    assert dedouble("1100") == "1100"
    assert dedouble("Total 88 88") == "Total 88 88"
    assert dedouble("2 0.15 to <0.25 0.19 0.19 29,630 26,267 51 – 0.18") != ""


def test_a_line_with_one_undoubled_word_is_not_changed() -> None:
    assert dedouble("IIRRBA") == "IIRRBA"
    assert dedouble("IIRRB") == "IIRRB"  # odd length
    assert dedouble("IIRRBB 88 Page") == "IIRRBB 88 Page"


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
