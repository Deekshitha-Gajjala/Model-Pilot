from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AIRequest(Base):
    __tablename__ = "ai_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[str] = mapped_column(
        String(36), unique=True, nullable=False, default=lambda: str(uuid4())
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    module: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="success")
    query: Mapped[str | None] = mapped_column(Text, nullable=True)
    routing_category: Mapped[str | None] = mapped_column(String(16), nullable=True)
    selected_model: Mapped[str | None] = mapped_column(String(128), nullable=True)
    latency_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    error_category: Mapped[str | None] = mapped_column(String(64), nullable=True)

    model_executions: Mapped[list["ModelExecution"]] = relationship(
        back_populates="ai_request", cascade="all, delete-orphan"
    )
    agent_executions: Mapped[list["AgentExecution"]] = relationship(
        back_populates="ai_request", cascade="all, delete-orphan"
    )
    evaluation_results: Mapped[list["EvaluationResult"]] = relationship(
        back_populates="ai_request", cascade="all, delete-orphan"
    )


class ModelExecution(Base):
    __tablename__ = "model_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_request_id: Mapped[int] = mapped_column(
        ForeignKey("ai_requests.id"), nullable=False
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    response: Mapped[str | None] = mapped_column(Text, nullable=True)
    latency_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    error_category: Mapped[str | None] = mapped_column(String(64), nullable=True)

    ai_request: Mapped["AIRequest"] = relationship(back_populates="model_executions")


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_request_id: Mapped[int | None] = mapped_column(
        ForeignKey("ai_requests.id"), nullable=True
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    task: Mapped[str] = mapped_column(Text, nullable=False)
    selected_tool: Mapped[str | None] = mapped_column(String(32), nullable=True)
    tool_success: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    task_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    final_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_category: Mapped[str | None] = mapped_column(String(64), nullable=True)

    ai_request: Mapped["AIRequest | None"] = relationship(
        back_populates="agent_executions"
    )


class EvaluationTestCase(Base):
    __tablename__ = "evaluation_test_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    suite: Mapped[str] = mapped_column(String(64), nullable=False, default="core")
    task: Mapped[str] = mapped_column(Text, nullable=False)
    expected_result: Mapped[str] = mapped_column(Text, nullable=False)
    expected_tool: Mapped[str] = mapped_column(String(32), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    results: Mapped[list["EvaluationResult"]] = relationship(
        back_populates="test_case"
    )


class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_request_id: Mapped[int | None] = mapped_column(
        ForeignKey("ai_requests.id"), nullable=True
    )
    test_case_id: Mapped[int | None] = mapped_column(
        ForeignKey("evaluation_test_cases.id"), nullable=True
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    suite_name: Mapped[str] = mapped_column(String(64), nullable=False)
    task_completion: Mapped[bool] = mapped_column(Boolean, nullable=False)
    tool_selection_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    tool_execution_success: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answer_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    failure_handled: Mapped[bool] = mapped_column(Boolean, nullable=False)
    actual_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)

    ai_request: Mapped["AIRequest | None"] = relationship(
        back_populates="evaluation_results"
    )
    test_case: Mapped["EvaluationTestCase | None"] = relationship(
        back_populates="results"
    )
