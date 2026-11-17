"""Writing the band table and the source record."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest
from conftest import fixture_text

from pillar3_pd_backtest import build, demo
from pillar3_pd_backtest.parsers import Band, rbc
from pillar3_pd_backtest.sources import BANKS, INTERIM_DIR, SOURCES, sha256_of, write_sources_json


def test_sources_cover_five_banks_with_pages() -> None:
    assert BANKS == ("rbc", "td", "bns", "cibc", "nbc")
    assert SOURCES["cibc"].pd_band_scheme == "bank's own"
    assert all(s.cr9_pages and s.url.startswith("https://") for s in SOURCES.values())
    assert SOURCES["nbc"].obligor_unit_quote == "Represents the number of retail accounts."


def test_sha256_and_sources_json(tmp_path: Path) -> None:
    (tmp_path / SOURCES["rbc"].file).write_bytes(b"abc")
    out = tmp_path / "out" / "sources.json"
    record = write_sources_json(tmp_path, out)
    assert record["rbc"]["sha256"] == hashlib.sha256(b"abc").hexdigest()
    assert sha256_of(tmp_path / SOURCES["rbc"].file) == record["rbc"]["sha256"]
    assert record["td"]["sha256"] is None  # file not present
    assert json.loads(out.read_text(encoding="utf-8"))["rbc"]["cr9_pages"] == [69, 70, 71, 72, 73]


def test_bands_csv_has_source_columns(tmp_path: Path) -> None:
    rows = rbc.parse(fixture_text("rbc_sample.txt"))
    path = tmp_path / "bands.csv"
    build.write_bands_csv(rows, path)
    with path.open(encoding="utf-8") as handle:
        written = list(csv.DictReader(handle))
    assert len(written) == 3
    for column in ("source_file", "pdf_page", "table_title", "obligor_unit", "pd_band_scheme"):
        assert written[0][column]
    assert written[0]["pd_band_scheme"] == "BCBS prescribed"


def test_build_from_interim_text(tmp_path: Path) -> None:
    interim = tmp_path / "interim"
    interim.mkdir()
    for bank in BANKS:
        src = INTERIM_DIR / f"{bank}_cr9_pages.txt"
        if not src.exists():
            pytest.skip("data/interim is missing")
        (interim / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    rows = build.build(raw_dir=tmp_path / "raw", interim_dir=interim, reports_dir=tmp_path / "r")
    assert (tmp_path / "r" / "bands.csv").exists()
    assert (tmp_path / "r" / "sources.json").exists()
    assert len(rows) > 300


def test_main_prints_counts(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = rbc.parse(fixture_text("rbc_sample.txt"))

    def fake_build(refresh: bool = False) -> list[Band]:
        return sample

    monkeypatch.setattr(build, "build", fake_build)
    assert build.main([]) == 0
    assert "rbc: 3 retail bands" in capsys.readouterr().out


def test_demo_prints_a_table(capsys: pytest.CaptureFixture[str]) -> None:
    assert demo.main() == 0
    out = capsys.readouterr().out
    assert "HELOCs" in out and "nbc" in out
    assert "rows from 5 banks" in out
