from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


Category = Literal["defect", "configuration", "training", "feature_request", "unresolved"]
Priority = Literal["low", "medium", "high", "critical"]


class SupportRequest(BaseModel):
    message: str = Field(min_length=4, max_length=4000)
    customer_name: str = Field(default="Demo customer", max_length=120)
    environment: str = Field(default="Web app, production-like demo", max_length=300)


class Citation(BaseModel):
    source_id: str
    title: str
    excerpt: str


class TicketDraft(BaseModel):
    title: str
    description: str
    expected_outcome: str
    actual_behaviour: str
    reproduction_steps: list[str]
    business_impact: str
    priority: Priority
    category: Category
    environment: str
    missing_evidence: list[str]
    acceptance_criteria: list[str]


class AgentResult(BaseModel):
    request_id: str
    classification: Category
    decision: Literal["resolve", "clarify", "escalate"]
    response: str
    follow_up_questions: list[str]
    citations: list[Citation]
    evidence_signals: list[str]
    confidence_label: Literal["high", "medium", "low"]
    ticket: TicketDraft | None = None
    trace_id: str | None = None
    hosted_evaluation_status: Literal["not_run", "completed", "failed"] = "not_run"


class ReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer: str = Field(default="Demo reviewer", max_length=120)

