from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.dependencies import get_db
from monitoring.analytics import (
    get_costs,
    get_latency,
    get_overview,
    get_usage,
    parse_filter_datetime,
)
from database.models import AIRequest

monitoring_router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])


def date_range(
    start: str | None = Query(default=None),
    end: str | None = Query(default=None),
):
    try:
        return (
            parse_filter_datetime(start),
            parse_filter_datetime(end),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Dates must use ISO-8601 format",
        ) from exc


@monitoring_router.get("/overview")
def monitoring_overview(
    dates=Depends(date_range),
    db: Session = Depends(get_db),
):
    return get_overview(db, dates[0], dates[1])


@monitoring_router.get("/usage")
def monitoring_usage(
    dates=Depends(date_range),
    db: Session = Depends(get_db),
):
    return get_usage(db, dates[0], dates[1])


@monitoring_router.get("/costs")
def monitoring_costs(
    dates=Depends(date_range),
    db: Session = Depends(get_db),
):
    return get_costs(db, dates[0], dates[1])


@monitoring_router.get("/latency")
def monitoring_latency(
    dates=Depends(date_range),
    db: Session = Depends(get_db),
):
    return get_latency(db, dates[0], dates[1])
