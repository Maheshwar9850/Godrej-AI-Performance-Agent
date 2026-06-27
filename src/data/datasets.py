from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.data.cleaning import month_start, normalize_dataframe, to_cr
from src.data.excel_reader import RawSheet


@dataclass
class PreparedData:
    sales: pd.DataFrame
    construction: pd.DataFrame
    collections: pd.DataFrame
    summary_targets: pd.DataFrame
    sales_targets: pd.DataFrame
    collections_targets: pd.DataFrame
    construction_targets: pd.DataFrame
    ncf_targets: pd.DataFrame
    decision_items: pd.DataFrame


def _sheet_map(raw_sheets: list[RawSheet]) -> dict[str, pd.DataFrame]:
    return {sheet.sheet.lower(): normalize_dataframe(sheet.dataframe) for sheet in raw_sheets}


def prepare_datasets(raw_sheets: list[RawSheet]) -> PreparedData:
    sheets = _sheet_map(raw_sheets)
    sales = sheets.get("sales dump", pd.DataFrame()).rename(columns={
        "project_project_name": "project_name",
        "unit_number": "unit_number",
        "sap_customer_code": "customer_code",
        "primary_customer_full_name": "customer_name",
        "total_agreement_amount": "agreement_amount",
        "total_payment_received": "payment_received",
        "type": "product_type",
    })
    if not sales.empty:
        sales["booking_month"] = month_start(sales.get("booking_date"))
        sales["agreement_amount_cr"] = to_cr(sales.get("agreement_amount", 0))
        sales["payment_received_cr"] = to_cr(sales.get("payment_received", 0))
        sales["tower"] = sales["unit_number"].astype(str).str.extract(r"^[^-]+-([A-Za-z]+)")[0]

    construction = sheets.get("r5b - daily targets", pd.DataFrame()).rename(columns={
        "activity": "milestone",
        "actual_progress": "actual_progress_pct",
        "planned_cost_inr": "planned_cost",
        "actual_cost_inr": "actual_cost",
        "additional_cost_expected_inr": "additional_cost_expected",
    })
    if not construction.empty:
        construction["month"] = month_start(construction.get("planned_finish"))
        for column in ["actual_progress_pct", "delay_days"]:
            if column in construction.columns:
                construction[column] = pd.to_numeric(construction[column], errors="coerce")
        for column in ["planned_cost", "actual_cost", "additional_cost_expected"]:
            construction[f"{column}_cr"] = to_cr(construction.get(column, 0))

    collections = sheets.get("collections tracker", pd.DataFrame()).rename(columns={
        "sap_customer_code": "customer_code",
        "milestone_linked": "milestone",
        "amount_collected": "amount_collected",
        "outstanding_amount": "outstanding_amount",
    })
    if not collections.empty:
        collections["month"] = month_start(collections.get("due_date"))
        if "days_overdue" in collections.columns:
            collections["days_overdue"] = pd.to_numeric(collections["days_overdue"], errors="coerce")
        collections["amount_collected_cr"] = to_cr(collections.get("amount_collected", 0))
        collections["outstanding_amount_cr"] = to_cr(collections.get("outstanding_amount", 0))

    summary_targets = sheets.get("summary targets", pd.DataFrame())
    if not summary_targets.empty:
        summary_targets["month"] = month_start(summary_targets.get("month"))

    sales_targets = sheets.get("sales targets", pd.DataFrame())
    if not sales_targets.empty:
        sales_targets["month"] = month_start(sales_targets.get("month"))

    collections_targets = sheets.get("collections targets", pd.DataFrame())
    if not collections_targets.empty:
        collections_targets["month"] = month_start(collections_targets.get("month"))

    construction_targets = sheets.get("construction coc targets", pd.DataFrame())
    if not construction_targets.empty:
        construction_targets["month"] = month_start(construction_targets.get("month"))

    ncf_targets = sheets.get("ncf details target", pd.DataFrame())
    if not ncf_targets.empty:
        ncf_targets["month"] = month_start(ncf_targets.get("month"))

    return PreparedData(
        sales=sales,
        construction=construction,
        collections=collections,
        summary_targets=summary_targets,
        sales_targets=sales_targets,
        collections_targets=collections_targets,
        construction_targets=construction_targets,
        ncf_targets=ncf_targets,
        decision_items=sheets.get("decision items", pd.DataFrame()),
    )
