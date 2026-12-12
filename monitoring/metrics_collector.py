from sqlalchemy.orm import Session

from database.models import AIRequest, AgentExecution, ModelExecution


def collect_request_totals(db: Session) -> dict:
    requests = db.query(AIRequest).all()
    successful = sum(item.status == "success" for item in requests)
    failed = sum(item.status == "failed" for item in requests)
    return {
        "total": len(requests),
        "successful": successful,
        "failed": failed,
    }
