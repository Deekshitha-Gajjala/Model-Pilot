from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from uuid import uuid4

from agent.agent_executor import execute_agent_task
from backend.dependencies import get_db
from database.models import AgentExecution, AIRequest

agent_router = APIRouter(prefix="/api/agent", tags=["agent"])


class AgentRequest(BaseModel):
    task: str = Field(min_length=1, max_length=2000)


class AgentResponse(BaseModel):
    request_id: str
    task: str
    selected_tool: str
    tool_success: bool
    task_completed: bool
    final_answer: str
    error_category: str | None = None


@agent_router.post("/execute", response_model=AgentResponse)
def execute(payload: AgentRequest, db: Session = Depends(get_db)):
    request_id = str(uuid4())
    result = execute_agent_task(payload.task)

    ai_request = AIRequest(
        request_id=request_id,
        module="agent",
        status="success" if result.task_completed else "failed",
        query=payload.task,
        error_category=result.error_category,
    )
    db.add(ai_request)
    db.flush()
    db.add(
        AgentExecution(
            ai_request_id=ai_request.id,
            task=payload.task,
            selected_tool=result.selected_tool,
            tool_success=result.tool_success,
            task_completed=result.task_completed,
            final_answer=result.final_answer,
            error_category=result.error_category,
        )
    )
    db.commit()

    return AgentResponse(request_id=request_id, **vars(result))


@agent_router.get("/history")
def agent_history(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    executions = (
        db.query(AgentExecution)
        .order_by(AgentExecution.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "execution_id": item.id,
            "timestamp": item.timestamp.isoformat(),
            "task": item.task,
            "selected_tool": item.selected_tool,
            "tool_success": item.tool_success,
            "task_completed": item.task_completed,
            "final_answer": item.final_answer,
            "error_category": item.error_category,
        }
        for item in executions
    ]
