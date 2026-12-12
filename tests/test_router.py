from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app
from router.classifier import classify_query_complexity
from router.cost_calculator import estimate_cost
from router.model_registry import get_model_config


def test_complexity_rules_are_transparent():
    assert classify_query_complexity("What is 2 + 2?") == "SIMPLE"
    assert classify_query_complexity("Explain why this API returns an error") == "MEDIUM"
    assert classify_query_complexity(
        "Analyze and compare these architectures, then design a migration plan."
    ) == "COMPLEX"
    assert classify_query_complexity(" ".join(["detail"] * 45)) == "COMPLEX"


def test_cost_estimation_uses_model_configuration():
    model = get_model_config("SIMPLE")
    cost = estimate_cost(input_tokens=1_000_000, output_tokens=1_000_000, model=model)
    assert cost == 0.13


def test_router_api_and_history(monkeypatch):
    monkeypatch.setattr(settings, "model_mock_mode", True)

    with TestClient(app) as client:
        response = client.post(
            "/api/router/route",
            json={"query": "What is 2 + 2?"},
        )
        history = client.get("/api/router/history")
        models = client.get("/api/router/models")

    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "SIMPLE"
    assert body["selected_model"] == "llama-3.1-8b-instant"
    assert body["success"] is True
    assert body["response"].startswith("[Mock model response]")
    assert history.status_code == 200
    assert len(history.json()) >= 1
    assert models.status_code == 200
    assert len(models.json()["models"]) == 3
