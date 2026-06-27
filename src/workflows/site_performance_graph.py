from __future__ import annotations

from langgraph.graph import END, StateGraph

from src.models.schema import State
from src.agents.nodes import (
    business_rule_agent,
    cash_flow_agent,
    data_quality_agent,
    data_validation_agent,
    email_generator_agent,
    leadership_summary_agent,
    owner_action_agent,
    report_generator_agent,
    risk_detection_agent,
)


def human_review_router(state: dict) -> str:
    # State is converted to dict in conditional edges by langgraph in some versions, or passed as object. 
    # We will use dict get or object attribute safely.
    needs_review = state.get("needs_human_review") if isinstance(state, dict) else state.needs_human_review
    return "report_generator_agent" if needs_review else "leadership_summary_agent"


def build_workflow():
    graph = StateGraph(State)
    graph.add_node("data_validation_agent", data_validation_agent)
    graph.add_node("business_rule_agent", business_rule_agent)
    graph.add_node("risk_detection_agent", risk_detection_agent)
    graph.add_node("cash_flow_agent", cash_flow_agent)
    graph.add_node("data_quality_agent", data_quality_agent)
    graph.add_node("leadership_summary_agent", leadership_summary_agent)
    graph.add_node("email_generator_agent", email_generator_agent)
    graph.add_node("owner_action_agent", owner_action_agent)
    graph.add_node("report_generator_agent", report_generator_agent)

    graph.set_entry_point("data_validation_agent")
    graph.add_edge("data_validation_agent", "business_rule_agent")
    graph.add_edge("business_rule_agent", "risk_detection_agent")
    graph.add_edge("risk_detection_agent", "cash_flow_agent")
    graph.add_edge("cash_flow_agent", "data_quality_agent")
    graph.add_conditional_edges(
        "data_quality_agent",
        human_review_router,
        {
            "leadership_summary_agent": "leadership_summary_agent",
            "report_generator_agent": "report_generator_agent",
        },
    )
    graph.add_edge("leadership_summary_agent", "email_generator_agent")
    graph.add_edge("email_generator_agent", "owner_action_agent")
    graph.add_edge("owner_action_agent", "report_generator_agent")
    graph.add_edge("report_generator_agent", END)
    return graph.compile()

