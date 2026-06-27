from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.data.datasets import PreparedData


@dataclass(frozen=True)
class ValidationIssue:
    area: str
    severity: str
    message: str
    record_count: int = 0


def _missing_required(df: pd.DataFrame, dataset: str, required: set[str]) -> list[ValidationIssue]:
    missing = sorted(required - set(df.columns))
    if not missing:
        return []
    return [ValidationIssue(dataset, "high", f"Missing required columns: {', '.join(missing)}")]


def validate_prepared_data(data: PreparedData) -> pd.DataFrame:
    issues: list[ValidationIssue] = []
    issues += _missing_required(data.sales, "sales", {"project_name", "unit_number", "customer_code", "customer_name"})
    issues += _missing_required(data.collections, "collections", {"project_name", "unit_number", "customer_code", "customer_name", "milestone"})
    issues += _missing_required(data.construction, "construction", {"tower", "milestone", "delay_days"})

    for name, df, fields in [
        ("sales", data.sales, ["project_name", "unit_number", "customer_code", "customer_name"]),
        ("collections", data.collections, ["project_name", "unit_number", "customer_code", "customer_name", "milestone"]),
        ("construction", data.construction, ["tower", "milestone"]),
    ]:
        for field in fields:
            if field in df.columns:
                count = int(df[field].isna().sum() + (df[field].astype(str).str.strip() == "").sum())
                if count:
                    issues.append(ValidationIssue(name, "medium", f"Blank {field} values found", count))

    if {"unit_number", "customer_code"}.issubset(data.sales.columns) and {"unit_number", "customer_code"}.issubset(data.collections.columns):
        sales_keys = set(zip(data.sales["unit_number"].astype(str), data.sales["customer_code"].astype(str)))
        collection_keys = set(zip(data.collections["unit_number"].astype(str), data.collections["customer_code"].astype(str)))
        missing_in_sales = collection_keys - sales_keys
        if missing_in_sales:
            issues.append(ValidationIssue("data_linking", "high", "Collection records do not reconcile to sales by unit + customer code", len(missing_in_sales)))

    if "project_name" in data.sales.columns and "project_name" in data.sales_targets.columns:
        sales_projects = set(data.sales["project_name"].dropna().astype(str))
        target_projects = set(data.sales_targets["project_name"].dropna().astype(str))
        unmatched = sales_projects.symmetric_difference(target_projects)
        if unmatched:
            issues.append(ValidationIssue("data_linking", "medium", f"Project names differ across actuals and AOP: {', '.join(sorted(unmatched)[:8])}", len(unmatched)))

    return pd.DataFrame([issue.__dict__ for issue in issues])

