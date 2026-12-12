from fastapi import APIRouter, Response

from ...services.rag_service import get_rag

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/health/ready")
async def ready(response: Response):
    try:
        r = get_rag().readiness()
    except Exception as e:
        response.status_code = 503
        return {"status": "not_ready", "error": type(e).__name__}
    ok = r["passages_loaded"] > 0 and r["qdrant_collection"]
    if not ok:
        response.status_code = 503
    return {"status": "ready" if ok else "not_ready", **r}
