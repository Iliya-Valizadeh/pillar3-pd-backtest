"""The committed result files must be what `make eval` makes from the committed inputs.

CI does not run `make eval`, so without this test a change to the code could leave
reports/ stale and nothing would fail.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from pillar3_pd_backtest import multiyear, report


@pytest.fixture(scope="module")
def fresh(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("rerun")
    (root / "reports").mkdir()
    for name in ("bands.csv", "sources.json"):
        shutil.copyfile(report.ROOT / "reports" / name, root / "reports" / name)
    report.run(root, draw=False)
    return root


@pytest.mark.parametrize("name", ["backtest_summary.json", "backtest_bands.csv"])
def test_committed_reports_regenerate_from_the_committed_inputs(fresh: Path, name: str) -> None:
    new = (fresh / "reports" / name).read_text(encoding="utf-8")
    committed = (report.ROOT / "reports" / name).read_text(encoding="utf-8")
    assert new == committed, f"reports/{name} is stale: run `make eval` and commit it"


@pytest.fixture(scope="module")
def fresh_years(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("rerun_years")
    (root / "reports").mkdir()
    for name in ("bands.csv", "history_bands.csv"):
        shutil.copyfile(report.ROOT / "reports" / name, root / "reports" / name)
    multiyear.run(root, draw=False)
    return root


@pytest.mark.parametrize("name", ["multiyear_bands.csv", "multiyear_series.csv"])
def test_five_year_tables_regenerate(fresh_years: Path, name: str) -> None:
    new = (fresh_years / "reports" / name).read_text(encoding="utf-8")
    committed = (report.ROOT / "reports" / name).read_text(encoding="utf-8")
    assert new == committed, f"reports/{name} is stale: run `make multiyear` and commit it"


def _simulated(summary: dict[str, Any]) -> list[dict[str, Any]]:
    """Take the simulated counts out, so they can be compared with a small margin."""
    return [
        summary[s]["pooled"].pop("chance_with_shared_shock") for s in multiyear.SEGMENTS.values()
    ]


def test_five_year_summary_regenerates(fresh_years: Path) -> None:
    """Everything matches. A rounding difference between machines can move a random draw."""
    path = Path("reports") / "multiyear_summary.json"
    new = json.loads((fresh_years / path).read_text(encoding="utf-8"))
    committed = json.loads((report.ROOT / path).read_text(encoding="utf-8"))
    for a, b in zip(_simulated(new), _simulated(committed), strict=True):
        assert a.keys() == b.keys()
        for name in a:
            assert a[name] == pytest.approx(b[name], rel=0.02, abs=1.0)
    assert new == committed, "run `make multiyear` and commit reports/multiyear_summary.json"
