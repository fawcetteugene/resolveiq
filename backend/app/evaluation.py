from __future__ import annotations

import csv
import json
import os
import time
import uuid
from pathlib import Path
from typing import Any


def local_checks(output: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    citations = output.get("citations", [])
    ticket = output.get("ticket") or {}
    grounding = bool(citations) if expected.get("needs_evidence", True) else True
    complete = all(ticket.get(key) for key in ("title", "description", "priority", "category")) if expected.get("needs_ticket") else True
    category_ok = output.get("classification") == expected.get("category")
    decision_ok = output.get("decision") == expected.get("decision")
    hallucination_safe = not any(word in output.get("response", "").lower() for word in ("refunded", "changed", "granted", "completed"))
    return {
        "correctness": int(category_ok and decision_ok),
        "grounding": int(grounding),
        "hallucination_safety": int(hallucination_safe),
        "escalation_accuracy": int(decision_ok),
        "ticket_completeness": int(complete),
    }


def run_evaluation(cases: list[dict[str, Any]], agent_fn, baseline: bool = False) -> dict[str, Any]:
    rows = []
    started = time.perf_counter()
    for case in cases:
        result = agent_fn(case["message"], baseline=baseline)
        scores = local_checks(result.model_dump(), case)
        rows.append({"case_id": case["id"], **scores, "decision": result.decision, "trace_id": result.trace_id})
    metrics = {key: round(sum(row[key] for row in rows) / len(rows) * 100, 1) for key in ("correctness", "grounding", "hallucination_safety", "escalation_accuracy", "ticket_completeness")}
    metrics["latency_ms"] = round((time.perf_counter() - started) * 1000 / max(len(rows), 1), 1)
    return {"run_id": str(uuid.uuid4()), "mode": "local_deterministic", "baseline": baseline, "metrics": metrics, "rows": rows, "hosted_status": "not_run"}


def maybe_future_agi_eval(output: str, context: str) -> dict[str, Any]:
    """Use the supported local SDK when installed; never claim a hosted result here."""
    try:
        from fi.alk import evals  # type: ignore
        result = evals.evaluate("contains", output=output, keyword="source")
        return {"status": "completed", "sdk": "agent-learning-kit==0.3.8", "metric": "contains", "passed": bool(result.passed), "score": result.score}
    except Exception as exc:
        return {"status": "not_run", "reason": f"SDK unavailable or local metric failed: {type(exc).__name__}"}


def export_report(report: dict[str, Any], directory: str = "data") -> tuple[str, str]:
    Path(directory).mkdir(exist_ok=True)
    report_id = report.get("run_id") or report.get("improved", {}).get("run_id", "latest")
    json_path = str(Path(directory) / f"evaluation-{report_id}.json")
    csv_path = str(Path(directory) / f"evaluation-{report_id}.csv")
    Path(json_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    rows = report.get("rows") or report.get("improved", {}).get("rows", [])
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys() if rows else ["case_id"])
        writer.writeheader()
        writer.writerows(rows)
    return json_path, csv_path
