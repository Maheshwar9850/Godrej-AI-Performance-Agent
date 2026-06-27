from __future__ import annotations

import pandas as pd

from src.data.cleaning import canonical_column, month_start, to_cr


def test_canonical_column() -> None:
    assert canonical_column("Project: Project Name") == "project_project_name"


def test_month_start() -> None:
    result = month_start(pd.Series(["2026-04-15"]))
    assert str(result.iloc[0].date()) == "2026-04-01"


def test_to_cr_converts_inr_values() -> None:
    result = to_cr(pd.Series([10_000_000]))
    assert result.iloc[0] == 1

