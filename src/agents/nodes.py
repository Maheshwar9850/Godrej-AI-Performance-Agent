from __future__ import annotations

import pandas as pd

from src.business_rules.engine import BusinessRuleEngine
from src.data.datasets import prepare_datasets
from src.data.excel_reader import read_input_directory
from src.data.validation import validate_prepared_data
from src.llm.gemini_client import GeminiClient
from src.llm.prompts import render_email_prompt, render_leadership_prompt, render_risk_insight_prompt
from src.reports.diagrams import write_architecture_docs
from src.reports.excel_report import write_excel_report
from src.reports.markdown_report import write_markdown_report
from src.reports.pdf_report import write_pdf_summary
from src.services.kpis import build_all_kpis


def data_validation_agent(state: dict) -> dict:
    raw_sheets = read_input_directory(state["settings"].input_dir)
    prepared = prepare_datasets(raw_sheets)
    validation = validate_prepared_data(prepared)
    state.update({"raw_sheets": raw_sheets, "data": prepared, "validation_issues": validation})
    return state


def business_rule_agent(state: dict) -> dict:
    kpis = build_all_kpis(state["data"])
    rules = BusinessRuleEngine().evaluate(state["data"], kpis, state["validation_issues"])
    state.update({"kpis": kpis, **rules})
    return state


def risk_detection_agent(state: dict) -> dict:
    risks = state.get("risk_register", pd.DataFrame())
    state["risk_summary"] = {
        "total_risks": int(len(risks)),
        "red_risks": int((risks.get("severity", pd.Series(dtype=str)) == "red").sum()) if not risks.empty else 0,
        "amber_risks": int((risks.get("severity", pd.Series(dtype=str)) == "amber").sum()) if not risks.empty else 0,
    }
    if risks.empty:
        state["ai_insights"] = pd.DataFrame(columns=["insight_type", "content", "llm_used"])
        return state

    top_risks = risks.sort_values("severity", ascending=False).head(10)
    risk_records = top_risks[["area", "project_name", "owner", "severity", "reason", "recommended_action"]].to_string(index=False)
    fallback = "\n".join(
        f"- {row.area}: {row.reason} Recommended intervention: {row.recommended_action}"
        for row in top_risks.itertuples()
    )
    insight = state["gemini"].generate(render_risk_insight_prompt(risk_records), fallback)
    state["ai_insights"] = pd.DataFrame(
        [{
            "insight_type": "Top risk explanations and recommended interventions",
            "content": insight,
            "llm_used": "Gemini" if state["gemini"].enabled else "Deterministic fallback",
        }]
    )
    return state


def cash_flow_agent(state: dict) -> dict:
    cash_flow = state["kpis"].get("cash_flow", pd.DataFrame())
    state["cash_flow_summary"] = {
        "net_cash_flow_cr": float(cash_flow.get("net_cash_flow_cr", pd.Series(dtype=float)).sum()) if not cash_flow.empty else 0,
        "variance_vs_aop_cr": float(cash_flow.get("variance_vs_aop_cr", pd.Series(dtype=float)).sum()) if not cash_flow.empty else 0,
    }
    return state


def leadership_summary_agent(state: dict) -> dict:
    summary = state.get("risk_summary", {})
    cash = state.get("cash_flow_summary", {})
    fallback = (
        f"Month-end review found {summary.get('total_risks', 0)} risks, including "
        f"{summary.get('red_risks', 0)} red items. Net cash flow is "
        f"{cash.get('net_cash_flow_cr', 0):.2f} Cr with variance vs AOP of "
        f"{cash.get('variance_vs_aop_cr', 0):.2f} Cr. Leadership should focus on overdue "
        "collections, construction delays, cost overruns, and source-data mismatches before closure."
    )
    prompt = render_leadership_prompt(summary, cash)
    state["leadership_summary"] = state["gemini"].generate(prompt, fallback)
    return state


def email_generator_agent(state: dict) -> dict:
    communications = state.get("communications", pd.DataFrame()).copy()
    if not communications.empty:
        communications["draft_message"] = communications["draft_message"].map(
            lambda msg: state["gemini"].generate(
                render_email_prompt(msg),
                msg,
            )
        )
    state["communications"] = communications
    return state


def owner_action_agent(state: dict) -> dict:
    actions = state.get("owner_actions", pd.DataFrame())
    state["owner_action_count"] = int(len(actions))
    return state


def data_quality_agent(state: dict) -> dict:
    issues = state.get("validation_issues", pd.DataFrame())
    needs_review = bool(not issues.empty and (issues.get("severity") == "high").any())
    
    if hasattr(state, "needs_human_review"):
        state.needs_human_review = needs_review
    elif isinstance(state, dict):
        state["needs_human_review"] = needs_review

    if needs_review:
        print("\n" + "="*50)
        print("HUMAN REVIEW REQUIRED")
        print("="*50)
        print(f"Detected {len(issues)} data validation issues. Some are HIGH severity.")
        print("Please review the missing or conflicting inputs before continuing.")
        response = input("Type 'approve' to proceed with final outputs: ")
        
        if hasattr(state, "human_approved"):
            state.human_approved = response.strip().lower() == "approve"
        elif isinstance(state, dict):
            state["human_approved"] = response.strip().lower() == "approve"
            
    return state


def report_generator_agent(state: dict) -> dict:
    settings = state["settings"]
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    settings.report_dir.mkdir(parents=True, exist_ok=True)
    artifacts = {
        "excel": write_excel_report(settings.output_dir / "site_performance_reports.xlsx", state),
        "markdown": write_markdown_report(settings.report_dir / "leadership_summary.md", state),
        "pdf": write_pdf_summary(settings.report_dir / "month_end_summary.pdf", state),
        "architecture_docs": write_architecture_docs(settings.project_root / "docs" / "architecture.md"),
    }
    state["artifacts"] = artifacts
    return state
