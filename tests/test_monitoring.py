from fastapi.testclient import TestClient

from backend.main import app


def test_monitoring_empty_state():
    with TestClient(app) as client:
        overview = client.get("/api/monitoring/overview")
        usage = client.get("/api/monitoring/usage")
        costs = client.get("/api/monitoring/costs")
        latency = client.get("/api/monitoring/latency")

    assert overview.status_code == 200
    assert overview.json()["total_ai_requests"] >= 0
    assert usage.status_code == 200
    assert costs.status_code == 200
    assert latency.status_code == 200


def test_monitoring_after_router_execution():
    with TestClient(app) as client:
        client.post("/api/router/route", json={"query": "Hello"})
        overview = client.get("/api/monitoring/overview")
        usage = client.get("/api/monitoring/usage")

    assert overview.json()["total_ai_requests"] >= 1
    assert overview.json()["successful_requests"] >= 1
    assert usage.json()["models"]
