from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from database.models import (
    AIRequest,
    EvaluationResult,
    EvaluationTestCase,
)
from evaluator.evaluation_engine import run_evaluation
from evaluator.test_cases import CORE_TEST_CASES

evaluation_router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


class EvaluationRunRequest(BaseModel):
    suite: str = Field(default="core", min_length=1, max_length=64)


@evaluation_router.post("/run")
def run_evaluation_api(
    payload: EvaluationRunRequest,
    db: Session = Depends(get_db),
):
    if payload.suite != "core":
        raise HTTPException(status_code=404, detail="Evaluation suite not found")

    for test_case in CORE_TEST_CASES:
        stored = (
            db.query(EvaluationTestCase)
            .filter(EvaluationTestCase.name == test_case.name)
            .one_or_none()
        )
        if stored is None:
            db.add(
                EvaluationTestCase(
                    name=test_case.name,
                    suite=test_case.suite,
                    task=test_case.task,
                    expected_result=test_case.expected_result,
                    expected_tool=test_case.expected_tool,
                )
            )
    db.commit()

    request_id = str(uuid4())
    ai_request = AIRequest(
        request_id=request_id,
        module="evaluation",
        status="success",
    )
    db.add(ai_request)
    db.flush()

    results, metrics = run_evaluation(payload.suite)
    failed_cases = []

    for result in results:
        test_case = (
            db.query(EvaluationTestCase)
            .filter(EvaluationTestCase.name == result.test_case_name)
            .one()
        )
        db.add(
            EvaluationResult(
                ai_request_id=ai_request.id,
                test_case_id=test_case.id,
                suite_name=result.suite_name,
                task_completion=result.task_completion,
                tool_selection_correct=result.tool_selection_correct,
                tool_execution_success=result.tool_execution_success,
                answer_correct=result.answer_correct,
                failure_handled=result.failure_handled,
                actual_result=result.actual_result,
                passed=result.passed,
            )
        )
        if not result.passed:
            failed_cases.append(
                {
                    "test_case": result.test_case_name,
                    "actual_result": result.actual_result,
                }
            )
    db.commit()

    return {
        "request_id": request_id,
        "suite": payload.suite,
        "metrics": metrics,
        "failed_cases": failed_cases,
        "results": [
            {
                "test_case": result.test_case_name,
                "task_completion": result.task_completion,
                "tool_selection_correct": result.tool_selection_correct,
                "tool_execution_success": result.tool_execution_success,
                "answer_correct": result.answer_correct,
                "failure_handled": result.failure_handled,
                "actual_result": result.actual_result,
                "passed": result.passed,
            }
            for result in results
        ],
    }


@evaluation_router.get("/results")
def evaluation_results(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    results = (
        db.query(EvaluationResult)
        .order_by(EvaluationResult.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": item.id,
            "timestamp": item.timestamp.isoformat(),
            "suite_name": item.suite_name,
            "task_completion": item.task_completion,
            "tool_selection_correct": item.tool_selection_correct,
            "tool_execution_success": item.tool_execution_success,
            "answer_correct": item.answer_correct,
            "failure_handled": item.failure_handled,
            "actual_result": item.actual_result,
            "passed": item.passed,
        }
        for item in results
    ]


@evaluation_router.get("/summary")
def evaluation_summary(db: Session = Depends(get_db)):
    results = db.query(EvaluationResult).all()
    if not results:
        return {
            "total_runs": 0,
            "metrics": {
                "total": 0,
                "passed": 0,
                "overall_score": 0.0,
            },
        }

    from evaluator.metrics import calculate_metrics

    return {
        "total_runs": len({item.ai_request_id for item in results if item.ai_request_id}),
        "metrics": calculate_metrics(results),
    }
