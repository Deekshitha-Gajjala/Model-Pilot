from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import (
    AIRequest,
    AgentExecution,
    EvaluationResult,
    ModelExecution,
)


def parse_filter_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    return datetime.fromisoformat(normalized)


def apply_request_date_filter(
    query,
    start: datetime | None,
    end: datetime | None,
):
    if start is not None:
        query = query.filter(AIRequest.timestamp >= start)
    if end is not None:
        query = query.filter(AIRequest.timestamp <= end)
    return query


def get_overview(db: Session, start: datetime | None, end: datetime | None) -> dict:
    query = apply_request_date_filter(db.query(AIRequest), start, end)
    requests = query.all()
    total = len(requests)
    successful = sum(item.status == "success" for item in requests)
    failed = sum(item.status == "failed" for item in requests)
    average_latency = (
        round(sum(item.latency_ms for item in requests) / total, 3)
        if total
        else 0.0
    )

    eval_query = db.query(EvaluationResult)
    if start is not None:
        eval_query = eval_query.filter(EvaluationResult.timestamp >= start)
    if end is not None:
        eval_query = eval_query.filter(EvaluationResult.timestamp <= end)
    evaluation_results = eval_query.all()
    evaluation_score = (
        round(
            sum(item.passed for item in evaluation_results)
            / len(evaluation_results)
            * 100,
            2,
        )
        if evaluation_results
        else 0.0
    )

    return {
        "total_ai_requests": total,
        "successful_requests": successful,
        "failed_requests": failed,
        "average_latency_ms": average_latency,
        "total_input_tokens": sum(item.input_tokens for item in requests),
        "total_output_tokens": sum(item.output_tokens for item in requests),
        "total_tokens": sum(
            item.input_tokens + item.output_tokens for item in requests
        ),
        "estimated_api_cost": round(
            sum(item.estimated_cost for item in requests), 10
        ),
        "evaluation_score": evaluation_score,
        "recent_executions": [
            {
                "request_id": item.request_id,
                "timestamp": item.timestamp.isoformat(),
                "module": item.module,
                "status": item.status,
                "selected_model": item.selected_model,
                "latency_ms": item.latency_ms,
                "error_category": item.error_category,
            }
            for item in sorted(
                requests,
                key=lambda request: request.timestamp,
                reverse=True,
            )[:10]
        ],
    }


def get_usage(db: Session, start: datetime | None, end: datetime | None) -> dict:
    query = db.query(
        ModelExecution.model_name,
        func.count(ModelExecution.id),
        func.sum(ModelExecution.input_tokens),
        func.sum(ModelExecution.output_tokens),
    )
    if start is not None:
        query = query.filter(ModelExecution.timestamp >= start)
    if end is not None:
        query = query.filter(ModelExecution.timestamp <= end)
    rows = query.group_by(ModelExecution.model_name).all()
    return {
        "models": [
            {
                "model": model,
                "requests": count,
                "input_tokens": input_tokens or 0,
                "output_tokens": output_tokens or 0,
            }
            for model, count, input_tokens, output_tokens in rows
        ]
    }


def get_costs(db: Session, start: datetime | None, end: datetime | None) -> dict:
    query = db.query(ModelExecution)
    if start is not None:
        query = query.filter(ModelExecution.timestamp >= start)
    if end is not None:
        query = query.filter(ModelExecution.timestamp <= end)
    executions = query.all()
    by_model: dict[str, float] = {}
    for execution in executions:
        by_model[execution.model_name] = round(
            by_model.get(execution.model_name, 0.0) + execution.estimated_cost,
            10,
        )
    return {
        "total_cost": round(sum(by_model.values()), 10),
        "by_model": [
            {"model": model, "estimated_cost": cost}
            for model, cost in sorted(by_model.items())
        ],
    }


def get_latency(db: Session, start: datetime | None, end: datetime | None) -> dict:
    query = db.query(ModelExecution)
    if start is not None:
        query = query.filter(ModelExecution.timestamp >= start)
    if end is not None:
        query = query.filter(ModelExecution.timestamp <= end)
    executions = query.all()

    by_model: dict[str, list[float]] = {}
    for execution in executions:
        by_model.setdefault(execution.model_name, []).append(execution.latency_ms)

    return {
        "average_latency_ms": (
            round(
                sum(execution.latency_ms for execution in executions)
                / len(executions),
                3,
            )
            if executions
            else 0.0
        ),
        "by_model": [
            {
                "model": model,
                "average_latency_ms": round(sum(values) / len(values), 3),
                "executions": len(values),
            }
            for model, values in sorted(by_model.items())
        ],
    }
