from datetime import datetime
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from database.models import AIRequest, ModelExecution
from router.model_registry import list_model_configs
from router.model_router import route_query

api_router = APIRouter(prefix="/api/router", tags=["model-router"])


class RouteRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


class RouteResponse(BaseModel):
    request_id: str
    category: Literal["SIMPLE", "MEDIUM", "COMPLEX"]
    selected_model: str
    provider: str
    explanation: str
    response: str
    latency_ms: float
    input_tokens: int
    output_tokens: int
    estimated_cost: float
    success: bool
    fallback_used: bool


@api_router.post("/route", response_model=RouteResponse)
async def route(payload: RouteRequest, db: Session = Depends(get_db)):
    request_id = str(uuid4())
    result = await route_query(payload.query, request_id)

    ai_request = AIRequest(
        request_id=request_id,
        module="router",
        status="success" if result.success else "failed",
        query=payload.query,
        routing_category=result.category,
        selected_model=result.selected_model,
        latency_ms=result.latency_ms,
        input_tokens=result.input_tokens,
        output_tokens=result.output_tokens,
        estimated_cost=result.estimated_cost,
        error_category=result.error_category,
    )
    db.add(ai_request)
    db.flush()
    db.add(
        ModelExecution(
            ai_request_id=ai_request.id,
            provider=result.provider,
            model_name=result.selected_model,
            prompt=payload.query,
            response=result.response,
            latency_ms=result.latency_ms,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            estimated_cost=result.estimated_cost,
            success=result.success,
            error_category=result.error_category,
        )
    )
    db.commit()

    return result


@api_router.get("/history")
def router_history(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    requests = (
        db.query(AIRequest)
        .filter(AIRequest.module == "router")
        .order_by(AIRequest.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "request_id": item.request_id,
            "timestamp": item.timestamp.isoformat(),
            "query": item.query,
            "routing_category": item.routing_category,
            "selected_model": item.selected_model,
            "status": item.status,
            "latency_ms": item.latency_ms,
            "input_tokens": item.input_tokens,
            "output_tokens": item.output_tokens,
            "estimated_cost": item.estimated_cost,
            "error_category": item.error_category,
        }
        for item in requests
    ]


@api_router.get("/models")
def router_models():
    return {"models": list_model_configs()}
