"""Operational endpoints outside the versioned API prefix."""

from fastapi import APIRouter, Request
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.core.metrics import EVALUATION_QUEUE_PENDING

router = APIRouter(tags=["ops"])


@router.get("/metrics", include_in_schema=False)
async def metrics(request: Request) -> Response:
    """Prometheus text exposition for scrapers and uptime checks."""
    evaluation = getattr(request.app.state, "evaluation", None)
    if isinstance(evaluation, dict):
        queue = evaluation.get("queue")
        pending_count = getattr(queue, "pending_count", None)
        if callable(pending_count):
            try:
                EVALUATION_QUEUE_PENDING.set(await pending_count())
            except Exception:
                # Scraping must keep working when Redis blips; the gauge may be stale.
                pass

    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)