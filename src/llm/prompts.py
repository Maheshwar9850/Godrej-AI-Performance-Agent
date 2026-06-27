from __future__ import annotations

try:
    from langchain_core.prompts import PromptTemplate
except Exception:  # pragma: no cover - fallback for lean environments
    PromptTemplate = None


def render_leadership_prompt(risk_summary: dict, cash_summary: dict) -> str:
    template = (
        "You are writing a leadership-ready month-end site performance summary. "
        "Use only the supplied facts. Do not invent numbers.\n\n"
        "Risk summary: {risk_summary}\n"
        "Cash flow summary: {cash_summary}\n\n"
        "Return: executive summary, top risks, and immediate decisions required."
    )
    if PromptTemplate is None:
        return template.format(risk_summary=risk_summary, cash_summary=cash_summary)
    return PromptTemplate.from_template(template).format(
        risk_summary=risk_summary,
        cash_summary=cash_summary,
    )


def render_email_prompt(message: str) -> str:
    template = (
        "Polish this stakeholder action email for a professional leadership review. "
        "Preserve facts, owners, actions, and dates exactly.\n\n{message}"
    )
    if PromptTemplate is None:
        return template.format(message=message)
    return PromptTemplate.from_template(template).format(message=message)


def render_risk_insight_prompt(risk_records: str) -> str:
    template = (
        "You are supporting a real estate site leadership month-end review. "
        "Explain the supplied deterministic risk records in business language. "
        "Do not invent new metrics, dates, owners, or values. "
        "Return concise bullets with: risk explanation, business impact, and recommended intervention.\n\n"
        "Risk records:\n{risk_records}"
    )
    if PromptTemplate is None:
        return template.format(risk_records=risk_records)
    return PromptTemplate.from_template(template).format(risk_records=risk_records)
