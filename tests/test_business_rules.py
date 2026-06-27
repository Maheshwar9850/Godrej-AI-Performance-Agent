from __future__ import annotations

import pandas as pd

from src.business_rules.engine import BusinessRuleEngine
from src.data.datasets import PreparedData


def empty_data() -> PreparedData:
    return PreparedData(
        sales=pd.DataFrame(),
        construction=pd.DataFrame(),
        collections=pd.DataFrame(),
        summary_targets=pd.DataFrame(),
        sales_targets=pd.DataFrame(),
        collections_targets=pd.DataFrame(),
        construction_targets=pd.DataFrame(),
        ncf_targets=pd.DataFrame(),
        decision_items=pd.DataFrame(),
    )


def test_sales_risk_is_flagged_below_threshold() -> None:
    kpis = {
        "sales_kpis": pd.DataFrame(
            [{
                "project_name": "Project A",
                "sales_head": "Owner A",
                "sales_achievement_pct": 70,
            }]
        )
    }
    result = BusinessRuleEngine().evaluate(empty_data(), kpis, pd.DataFrame())
    risks = result["risk_register"]
    assert "Sales" in set(risks["area"])
    assert "Project A" in set(risks["project_name"])


def test_data_quality_issue_becomes_risk() -> None:
    validation = pd.DataFrame(
        [{"area": "data_linking", "severity": "high", "message": "Missing customer mapping", "record_count": 2}]
    )
    result = BusinessRuleEngine().evaluate(empty_data(), {}, validation)
    risks = result["risk_register"]
    assert "Data Quality" in set(risks["area"])
    assert "red" in set(risks["severity"])

