from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

from src.data.datasets import PreparedData


@dataclass(frozen=True)
class RuleConfig:
    sales_risk_threshold_pct: float = 80
    collections_risk_threshold_pct: float = 85
    collection_priority_days: int = 30
    construction_delay_days: int = 15
    cost_overrun_pct: float = 10
    action_due_days: int = 7


def _action_due(config: RuleConfig) -> str:
    return (date.today() + timedelta(days=config.action_due_days)).isoformat()


def _risk(area: str, project: str | None, owner: str | None, severity: str, reason: str, action: str, metric: str, config: RuleConfig) -> dict[str, object]:
    return {
        "area": area,
        "project_name": project,
        "owner": owner or "To be assigned",
        "severity": severity,
        "reason": reason,
        "metric_impacted": metric,
        "recommended_action": action,
        "due_date": _action_due(config),
    }


class BusinessRuleEngine:
    def __init__(self, config: RuleConfig | None = None) -> None:
        self.config = config or RuleConfig()

    def evaluate(self, data: PreparedData, kpis: dict[str, pd.DataFrame], validation_issues: pd.DataFrame) -> dict[str, pd.DataFrame]:
        risks: list[dict[str, object]] = []
        risks.extend(self._sales_risks(kpis.get("sales_kpis", pd.DataFrame())))
        risks.extend(self._product_mix_risks(kpis.get("product_mix", pd.DataFrame())))
        risks.extend(self._collection_risks(data, kpis.get("collections_kpis", pd.DataFrame())))
        risks.extend(self._construction_risks(data, kpis.get("construction_kpis", pd.DataFrame())))
        risks.extend(self._cost_risks(kpis.get("construction_kpis", pd.DataFrame())))
        risks.extend(self._cash_flow_risks(kpis.get("cash_flow", pd.DataFrame())))
        risks.extend(self._data_quality_risks(validation_issues))
        risks_df = pd.DataFrame(risks)
        risks_df = self._cross_functional_escalations(risks_df)
        actions_df = self._owner_actions(risks_df)
        communications_df = self._draft_communications(actions_df)
        return {"risk_register": risks_df, "owner_actions": actions_df, "communications": communications_df}

    def _sales_risks(self, sales: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if sales.empty or "sales_achievement_pct" not in sales:
            return risks
        failing = sales[sales["sales_achievement_pct"].fillna(0) < self.config.sales_risk_threshold_pct]
        for _, row in failing.iterrows():
            risks.append(_risk(
                "Sales",
                row.get("project_name"),
                row.get("sales_head"),
                "red",
                f"Booking achievement is {row.get('sales_achievement_pct', 0):.1f}% against AOP.",
                "Prepare recovery plan by product and channel; review open closures with site head.",
                "Booking value",
                self.config,
            ))
        return risks

    def _product_mix_risks(self, mix: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if mix.empty:
            return risks
        for _, row in mix.iterrows():
            for product in ["1bhk", "2bhk", "3bhk"]:
                actual = float(row.get(product, 0) or 0)
                target = float(row.get(f"{product}_units_target", 0) or 0)
                if target and actual < target * 0.8:
                    risks.append(_risk(
                        "Sales",
                        row.get("project_name"),
                        "Sales Head",
                        "amber",
                        f"{product.upper()} sales are {actual:.0f} units versus target {target:.0f}.",
                        f"Rebalance campaign and broker focus for {product.upper()} inventory.",
                        "Product mix",
                        self.config,
                    ))
        return risks

    def _collection_risks(self, data: PreparedData, collections: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if not collections.empty and "collection_achievement_pct" in collections:
            failing = collections[collections["collection_achievement_pct"].fillna(0) < self.config.collections_risk_threshold_pct]
            for _, row in failing.iterrows():
                risks.append(_risk(
                    "Collections",
                    row.get("project_name"),
                    "Collections Owner",
                    "red",
                    f"Collection achievement is {row.get('collection_achievement_pct', 0):.1f}% against target.",
                    "Prioritize overdue ledger and align demand follow-up with sales owner.",
                    "Collections",
                    self.config,
                ))
        if not data.collections.empty and "days_overdue" in data.collections:
            overdue = data.collections[pd.to_numeric(data.collections["days_overdue"], errors="coerce").fillna(0) > self.config.collection_priority_days]
            for _, row in overdue.iterrows():
                risks.append(_risk(
                    "Collections",
                    row.get("project_name"),
                    row.get("collections_owner"),
                    "red",
                    f"Customer {row.get('customer_name')} is overdue by {row.get('days_overdue')} days.",
                    "Call customer, confirm payment blocker, and update promise-to-pay date.",
                    "Overdue collections",
                    self.config,
                ))
        return risks

    def _construction_risks(self, data: PreparedData, construction: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if data.construction.empty:
            return risks
        delays = data.construction[pd.to_numeric(data.construction.get("delay_days"), errors="coerce").fillna(0) > self.config.construction_delay_days]
        for _, row in delays.iterrows():
            severity = "red" if float(row.get("delay_days", 0) or 0) > 30 else "amber"
            risks.append(_risk(
                "Construction",
                row.get("project_name"),
                row.get("responsible_owner"),
                severity,
                f"Milestone {row.get('milestone')} is delayed by {row.get('delay_days')} days.",
                "Publish recovery schedule with dependency owner and revised completion date.",
                "Construction progress",
                self.config,
            ))
            if pd.isna(row.get("delay_reason")) or str(row.get("delay_reason")).strip() == "":
                risks.append(_risk(
                    "Data Quality",
                    row.get("project_name"),
                    row.get("responsible_owner"),
                    "amber",
                    f"Delay reason is missing for milestone {row.get('milestone')}.",
                    "Update construction tracker with root cause for delayed milestone.",
                    "Clarification required",
                    self.config,
                ))
        return risks

    def _cost_risks(self, construction: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if construction.empty or "cost_variance_pct" not in construction:
            return risks
        overrun = construction[construction["cost_variance_pct"].fillna(0) > self.config.cost_overrun_pct]
        for _, row in overrun.iterrows():
            risks.append(_risk(
                "Cost of Construction",
                row.get("project_name"),
                "Finance / Construction",
                "red",
                f"Construction cost variance is {row.get('cost_variance_pct', 0):.1f}%.",
                "Validate cost forecast and approve mitigation for additional cost.",
                "CoC cost",
                self.config,
            ))
        return risks

    def _cash_flow_risks(self, cash_flow: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if cash_flow.empty:
            return risks
        leakage = cash_flow[cash_flow["variance_vs_aop_cr"].fillna(0) < 0]
        for _, row in leakage.iterrows():
            risks.append(_risk(
                "Cash Flow",
                row.get("project_name"),
                "Finance",
                "amber",
                f"Net cash flow is below AOP by {abs(row.get('variance_vs_aop_cr', 0)):.2f} Cr.",
                "Review collection acceleration and discretionary outflow controls.",
                "Net cash flow",
                self.config,
            ))
        return risks

    def _data_quality_risks(self, validation_issues: pd.DataFrame) -> list[dict[str, object]]:
        risks: list[dict[str, object]] = []
        if validation_issues.empty:
            return risks
        for _, row in validation_issues.iterrows():
            risks.append(_risk(
                "Data Quality",
                None,
                "PMO / Data Owner",
                "amber" if row.get("severity") != "high" else "red",
                row.get("message"),
                "Clarify source data and correct the monthly input file before leadership review.",
                row.get("area"),
                self.config,
            ))
        return risks

    def _cross_functional_escalations(self, risks: pd.DataFrame) -> pd.DataFrame:
        if risks.empty or "project_name" not in risks:
            return risks
        output = risks.copy()
        for project, group in risks.dropna(subset=["project_name"]).groupby("project_name"):
            areas = set(group["area"])
            if "Sales" in areas and ({"Collections", "Construction"} & areas):
                output = pd.concat([output, pd.DataFrame([_risk(
                    "Cross-functional Escalation",
                    project,
                    "Site Head",
                    "red",
                    "Sales risk overlaps with collections or construction risk.",
                    "Run joint recovery huddle across Sales, Collections, Construction and Finance.",
                    "Leadership escalation",
                    self.config,
                )])], ignore_index=True)
        return output

    def _owner_actions(self, risks: pd.DataFrame) -> pd.DataFrame:
        if risks.empty:
            return pd.DataFrame(columns=["owner", "project_name", "area", "action", "due_date", "severity"])
        return risks.rename(columns={"recommended_action": "action"})[
            ["owner", "project_name", "area", "action", "due_date", "severity", "reason"]
        ].drop_duplicates()

    def _draft_communications(self, actions: pd.DataFrame) -> pd.DataFrame:
        drafts: list[dict[str, str]] = []
        if actions.empty:
            return pd.DataFrame(drafts)
        for owner, group in actions.groupby("owner"):
            bullets = "\n".join(f"- {row.area}: {row.action} Due: {row.due_date}" for row in group.itertuples())
            drafts.append({
                "owner": owner,
                "subject": "Month-end site performance actions",
                "draft_message": f"Hi {owner},\n\nPlease review the following month-end actions:\n{bullets}\n\nRegards,\nAI Site Performance Agent",
            })
        return pd.DataFrame(drafts)

