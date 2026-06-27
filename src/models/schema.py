from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):
    table: str
    issue: str
    severity: str = "red"


class RiskRecord(BaseModel):
    project_name: str
    area: str
    risk_description: str
    metric_impacted: str
    suggested_owner: str
    required_action: str
    severity: str = "amber"


class State(BaseModel, extra="allow"):
    settings: Any = None
    gemini: Any = None
    data: Any = None
    kpis: dict[str, Any] = Field(default_factory=dict)
    
    # Typed collections for enterprise-grade processing
    validation_issues: list[ValidationIssue] = Field(default_factory=list)
    risks: list[RiskRecord] = Field(default_factory=list)
    actions: list[RiskRecord] = Field(default_factory=list)
    
    needs_human_review: bool = False
    human_approved: bool = False
    
    risk_summary: dict[str, Any] = Field(default_factory=dict)
    cash_flow_summary: dict[str, Any] = Field(default_factory=dict)
    leadership_summary: str = "Pending human review."
    
    artifacts: dict[str, str] = Field(default_factory=dict)
    
    def __getitem__(self, item):
        return getattr(self, item)

    def __setitem__(self, key, value):
        setattr(self, key, value)
        
    def get(self, key, default=None):
        return getattr(self, key, default)
        
    def update(self, other: dict):
        for k, v in other.items():
            setattr(self, k, v)
