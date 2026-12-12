from fastapi.testclient import TestClient

from backend.main import app
from evaluator.evaluation_engine import run_evaluation
from evaluator.metrics import calculate_metrics


def test_evaluation_engine_runs_core_suite():
    results, metrics = run_evaluation("core")
    assert len(results) == 6
    assert metrics["total"] == 6
    assert metrics["overall_score"] == 100


def test_evaluation_metrics_empty_state():
    metrics = calculate_metrics([])
    assert metrics["total"] == 0
    assert metrics["overall_score"] == 0.0


def test_evaluation_api_persists_results():
    with TestClient(app) as client:
        run_response = client.post(
            "/api/evaluation/run",
            json={"suite": "core"},
        )
        results_response = client.get("/api/evaluation/results")
        summary_response = client.get("/api/evaluation/summary")

    assert run_response.status_code == 200
    run_body = run_response.json()
    assert run_body["metrics"]["total"] == 6
    assert len(run_body["results"]) == 6
    assert results_response.status_code == 200
    assert len(results_response.json()) >= 6
    assert summary_response.status_code == 200
