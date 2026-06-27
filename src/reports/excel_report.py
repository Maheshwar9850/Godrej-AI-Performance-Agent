from __future__ import annotations

from pathlib import Path

import pandas as pd


def _safe_sheet_name(name: str) -> str:
    return name[:31].replace("/", "-").replace("\\", "-")


def _write(writer: pd.ExcelWriter, name: str, df: pd.DataFrame) -> None:
    if df is None or df.empty:
        pd.DataFrame({"message": ["No records generated"]}).to_excel(
            writer,
            sheet_name=_safe_sheet_name(name),
            index=False,
        )
        return
    df.to_excel(writer, sheet_name=_safe_sheet_name(name), index=False)


def write_excel_report(path: Path, state: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = state["data"]
    kpis = state.get("kpis", {})
    tables = {
        "Master Data": kpis.get("master_dataframe"),
        "Cash Flow Report": kpis.get("cash_flow"),
        "Progress Sales": kpis.get("sales_kpis"),
        "Progress Collections": kpis.get("collections_kpis"),
        "Progress Construction": kpis.get("construction_kpis"),
        "Product Mix": kpis.get("product_mix"),
        "Risk Register": state.get("risk_register"),
        "AI Insights": state.get("ai_insights"),
        "Escalation Summary": state.get("risk_register"),
        "Owner Action Plan": state.get("owner_actions"),
        "Draft Communications": state.get("communications"),
        "Data Quality Report": state.get("validation_issues"),
        "Sales Clean": data.sales,
        "Collections Clean": data.collections,
        "Construction Clean": data.construction,
    }
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, df in tables.items():
            _write(writer, name, df)
    return str(path)
