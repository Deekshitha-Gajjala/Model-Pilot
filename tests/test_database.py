from sqlalchemy import inspect
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from database.connection import Base
from database import models
from backend.main import app


def test_database_models_create_and_persist(tmp_path):
    database_path = tmp_path / "modelpilot-test.db"
    test_engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=test_engine)

    inspector = inspect(test_engine)
    assert {
        "ai_requests",
        "model_executions",
        "agent_executions",
        "evaluation_test_cases",
        "evaluation_results",
    }.issubset(set(inspector.get_table_names()))

    TestSession = sessionmaker(bind=test_engine)
    with TestSession() as db:
        request = models.AIRequest(
            module="router",
            status="success",
            query="What is 2 + 2?",
            routing_category="SIMPLE",
            selected_model="test-model",
        )
        db.add(request)
        db.commit()
        db.refresh(request)

        assert request.id is not None
        assert request.request_id

        stored = db.query(models.AIRequest).filter_by(id=request.id).one()
        assert stored.query == "What is 2 + 2?"


def test_general_api_endpoints():
    with TestClient(app) as client:
        root_response = client.get("/")
        health_response = client.get("/health")

    assert root_response.status_code == 200
    assert root_response.json() == {"name": "ModelPilot", "status": "running"}
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "healthy"
