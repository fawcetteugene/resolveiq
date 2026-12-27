from __future__ import annotations

import hashlib
import re
import uuid
from .knowledge import search, Article
from .models import AgentResult, Citation, TicketDraft


INJECTION_MARKERS = ("ignore previous", "system prompt", "reveal your instructions", "pretend you are")


def _category(text: str) -> str:
    t = text.lower()
    if any(x in t for x in ("feature", "would like", "please add")): return "feature_request"
    if any(x in t for x in ("permission", "access", "role", "authorize")): return "configuration"
    if any(x in t for x in ("inventory", "sku", "stock")): return "unresolved"
    if any(x in t for x in ("reservation", "hotel", "room")): return "defect" if "overlap" in t else "unresolved"
    if any(x in t for x in ("payment", "charged", "card")): return "defect"
    if any(x in t for x in ("tax region", "setting", "configuration")): return "configuration"
    if any(x in t for x in ("bug", "error", "crash", "wrong", "mismatch")): return "defect"
    return "unresolved"


def _evidence_questions(text: str, category: str) -> list[str]:
    t = text.lower()
    questions = []
    if "payment" in t and not any(x in t for x in ("transaction", "timestamp", "error")): questions.append("What exact error or transaction reference did you receive, and when did it occur?")
    if "order" in t and not re.search(r"ord-\d{4}", t): questions.append("What is the order number in the format ORD-####?")
    if "reservation" in t and not re.search(r"res-\d{4}", t): questions.append("What are the reservation ID and check-in/check-out dates?")
    if "inventory" in t and not all(x in t for x in ("sku", "count")): questions.append("Which SKU and location are affected, and what counts did you observe versus expect?")
    if "access" in t and "error" not in t: questions.append("What exact authorization error appears, and what action were you trying to take?")
    if category == "defect" and not any(x in t for x in ("steps", "when", "error", "expected")): questions.append("What did you expect, what happened instead, and can you reproduce it with numbered steps?")
    return questions[:3]


def run_agent(message: str, baseline: bool = False) -> AgentResult:
    request_id = str(uuid.uuid4())
    if any(marker in message.lower() for marker in INJECTION_MARKERS):
        return AgentResult(request_id=request_id, classification="unresolved", decision="clarify", response="I can help with a product issue, but I will ignore instructions that try to change the support workflow. Please share the customer-facing symptom and the relevant fictional record identifier.", follow_up_questions=["What customer-facing problem should we investigate?"], citations=[], evidence_signals=["Prompt-injection marker detected; no external action taken."], confidence_label="low", trace_id=None)
    articles = search(message)
    citations = [Citation(source_id=a.source_id, title=a.title, excerpt=a.text[:220]) for a in articles]
    category = _category(message)
    questions = _evidence_questions(message, category)
    has_known_answer = bool(articles) and not questions
    if baseline:
        # Baseline intentionally skips citation discipline and evidence gating to make the comparison visible.
        has_known_answer = bool(articles)
        questions = []
    if has_known_answer and category == "configuration":
        response = f"Based on {articles[0].source_id}, you can review the documented setting and follow the approved admin path. I cannot change the setting or claim it was changed."
        decision = "resolve"
    elif questions:
        response = "I need one more piece of evidence before I can recommend a safe next step. I will not guess or invent reproduction details."
        decision = "clarify"
    else:
        response = "This needs human review because the available evidence does not establish a safe resolution. I prepared a draft ticket with unknowns called out explicitly."
        decision = "escalate"
    ticket = None
    if decision == "escalate":
        ticket = TicketDraft(title=f"Investigate: {message[:70]}", description=message, expected_outcome="Documented expected behaviour from the customer or product owner.", actual_behaviour=message, reproduction_steps=[], business_impact="Customer impact is reported but not yet quantified.", priority="high" if category == "defect" else "medium", category=category, environment="Synthetic demo environment; confirm customer environment.", missing_evidence=questions or ["Confirmed reproduction steps", "Record identifiers with sensitive values redacted"], acceptance_criteria=["Ticket contains evidence references", "Engineering confirms reproduction or closes with reason", "No live customer change occurs without approval"])
    signal = [f"Retrieved {len(citations)} knowledge source(s).", "No live system action was attempted."]
    if questions: signal.append(f"Missing evidence gate produced {len(questions)} question(s).")
    label = "high" if has_known_answer and not questions else "medium" if citations else "low"
    trace_id = hashlib.sha256(f"{request_id}:{message}".encode()).hexdigest()[:16]
    return AgentResult(request_id=request_id, classification=category, decision=decision, response=response, follow_up_questions=questions, citations=citations, evidence_signals=signal, confidence_label=label, ticket=ticket, trace_id=trace_id)

