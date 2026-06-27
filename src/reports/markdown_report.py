from __future__ import annotations

from pathlib import Path


def write_markdown_report(path: Path, state: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    risk_summary = state.get("risk_summary", {})
    cash = state.get("cash_flow_summary", {})
    content = f"""# Month-End Site Performance Report

## Executive Summary

{state.get("leadership_summary", "Leadership summary pending human review.")}

## KPI Snapshot

- Total risks: {risk_summary.get("total_risks", 0)}
- Red risks: {risk_summary.get("red_risks", 0)}
- Amber risks: {risk_summary.get("amber_risks", 0)}
- Net cash flow: {cash.get("net_cash_flow_cr", 0):.2f} Cr
- Variance vs AOP: {cash.get("variance_vs_aop_cr", 0):.2f} Cr

## Human Review

- Required: {state.get("needs_human_review", False)}
- Reason: high-severity source-data issues are routed before AI narrative finalization.

## AI Insights

{_ai_insights_text(state)}

## Generated Outputs

- Main Excel workbook: `output/site_performance_reports.xlsx`
- PDF summary: `reports/month_end_summary.pdf`
- Architecture diagrams: `docs/architecture.md`
"""
    path.write_text(content, encoding="utf-8")
    return str(path)


def _ai_insights_text(state: dict) -> str:
    insights = state.get("ai_insights")
    if insights is None or insights.empty:
        return "No AI insight records generated."
    return "\n\n".join(
        f"Source: {row.llm_used}\n\n{row.content}"
        for row in insights.itertuples()
    )
