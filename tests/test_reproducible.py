"""The committed result files must be what `make eval` makes from the committed inputs.

CI does not run `make eval`, so without this test a change to the code could leave
reports/ stale and nothing would fail.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from pillar3_pd_backtest import report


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
