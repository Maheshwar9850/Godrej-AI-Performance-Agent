from __future__ import annotations

import pandas as pd

from src.data.datasets import PreparedData


def sales_kpis(data: PreparedData) -> pd.DataFrame:
    if data.sales.empty:
        return pd.DataFrame()
    actual = data.sales.groupby(["project_name", "booking_month"], dropna=False).agg(
        actual_booking_value_cr=("agreement_amount_cr", "sum"),
        actual_units=("unit_number", "nunique"),
    ).reset_index().rename(columns={"booking_month": "month"})
    targets = data.sales_targets[["project_name", "month", "booking_value_target", "total_units_target", "sales_head"]].copy()
    result = actual.merge(targets, on=["project_name", "month"], how="outer")
    result["sales_achievement_pct"] = result["actual_booking_value_cr"].fillna(0) / result["booking_value_target"].replace(0, pd.NA) * 100
    return result


def product_mix_kpis(data: PreparedData) -> pd.DataFrame:
    if data.sales.empty:
        return pd.DataFrame()
    actual = data.sales.pivot_table(
        index=["project_name", "booking_month"],
        columns="product_type",
        values="unit_number",
        aggfunc="nunique",
        fill_value=0,
    ).reset_index().rename(columns={"booking_month": "month"})
    actual.columns = [str(column).lower().replace(" ", "_") for column in actual.columns]
    targets = data.sales_targets[[
        "project_name", "month", "1bhk_units_target", "2bhk_units_target", "3bhk_units_target",
    ]].copy()
    return actual.merge(targets, on=["project_name", "month"], how="outer")


def collections_kpis(data: PreparedData) -> pd.DataFrame:
    if data.collections.empty:
        return pd.DataFrame()
    actual = data.collections.groupby(["project_name", "month"], dropna=False).agg(
        actual_collections_cr=("amount_collected_cr", "sum"),
        overdue_cr=("outstanding_amount_cr", "sum"),
        overdue_customers=("days_overdue", lambda s: int((pd.to_numeric(s, errors="coerce").fillna(0) > 30).sum())),
    ).reset_index()
    targets = data.ncf_targets[["project_name", "month", "collection_target"]].copy()
    result = actual.merge(targets, on=["project_name", "month"], how="outer")
    result["collection_achievement_pct"] = result["actual_collections_cr"].fillna(0) / result["collection_target"].replace(0, pd.NA) * 100
    return result


def construction_kpis(data: PreparedData) -> pd.DataFrame:
    if data.construction.empty:
        return pd.DataFrame()
    actual = data.construction.groupby(["tower", "month"], dropna=False).agg(
        avg_progress_pct=("actual_progress_pct", "mean"),
        max_delay_days=("delay_days", "max"),
        planned_cost_cr=("planned_cost_cr", "sum"),
        actual_cost_cr=("actual_cost_cr", "sum"),
        additional_cost_expected_cr=("additional_cost_expected_cr", "sum"),
    ).reset_index()
    actual["cost_variance_cr"] = actual["actual_cost_cr"].fillna(0) + actual["additional_cost_expected_cr"].fillna(0) - actual["planned_cost_cr"].fillna(0)
    actual["cost_variance_pct"] = actual["cost_variance_cr"] / actual["planned_cost_cr"].replace(0, pd.NA) * 100
    return actual


def cash_flow_kpis(data: PreparedData) -> pd.DataFrame:
    collections = collections_kpis(data)
    if collections.empty:
        return pd.DataFrame()
    ncf = data.ncf_targets.copy()
    result = collections.merge(ncf, on=["project_name", "month"], how="outer")
    other_cost_cols = [
        "other_cost_excl_land_interest", "marketing_brokerage", "mosa",
        "liaison_approvals", "income_tax", "other_outflow", "interest_cost",
    ]
    for column in other_cost_cols:
        if column not in result.columns:
            result[column] = 0
    result["cash_inflow_cr"] = result["actual_collections_cr"].fillna(0)
    result["cash_outflow_cr"] = result["coc_target"].fillna(0) + result[other_cost_cols].fillna(0).sum(axis=1)
    result["net_cash_flow_cr"] = result["cash_inflow_cr"] - result["cash_outflow_cr"]
    result["variance_vs_aop_cr"] = result["net_cash_flow_cr"] - result["gpl_pre_bd_ncf"].fillna(0)
    return result


def build_master_dataframe(data: PreparedData) -> pd.DataFrame:
    if data.sales.empty or data.collections.empty:
        return pd.DataFrame()
        
    # Start with sales as the base for customer data
    sales_subset = data.sales.copy()
    sales_subset = sales_subset.rename(columns={"booking_month": "month"})
    
    # Merge collections based on customer code and project
    collections_subset = data.collections.copy()
    master = sales_subset.merge(
        collections_subset, 
        on=["project_name", "customer_code"], 
        how="left", 
        suffixes=("_sales", "_coll")
    )
    
    # Optionally merge construction delays based on tower
    if not data.construction.empty:
        construction_subset = data.construction.groupby(["project_name", "tower"]).agg(
            avg_delay_days=("delay_days", "mean"),
            max_delay_days=("delay_days", "max")
        ).reset_index()
        master = master.merge(
            construction_subset, 
            on=["project_name", "tower"], 
            how="left"
        )
        
    return master


def build_all_kpis(data: PreparedData) -> dict[str, pd.DataFrame]:
    return {
        "master_dataframe": build_master_dataframe(data),
        "sales_kpis": sales_kpis(data),
        "product_mix": product_mix_kpis(data),
        "collections_kpis": collections_kpis(data),
        "construction_kpis": construction_kpis(data),
        "cash_flow": cash_flow_kpis(data),
    }
