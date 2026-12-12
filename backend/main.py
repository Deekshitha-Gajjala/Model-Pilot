from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.api.agent import agent_router
from backend.api.evaluation import evaluation_router
from backend.api.monitoring import monitoring_router
from backend.api.router import api_router
from database.connection import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ModelPilot",
    description="Intelligent LLMOps and Agent Evaluation Platform",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(api_router)
app.include_router(agent_router)
app.include_router(evaluation_router)
app.include_router(monitoring_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"name": "ModelPilot", "status": "running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "database": "configured"}
