"""Public read-only results + protected internal operations."""
from fastapi import APIRouter, BackgroundTasks, Depends

from ...core.config import Settings, get_settings
from ...services import indexing
from ...services.evaluation_service import read_results, run_evaluation
from ...services.rag_service import get_rag
from ..deps import internal_auth

public = APIRouter(prefix="/evaluation", tags=["evaluation"])
internal = APIRouter(prefix="/internal", tags=["internal"], dependencies=[Depends(internal_auth)])


@public.get("/results")
async def public_results(s: Settings = Depends(get_settings)):
    return read_results(s)


@internal.get("/dataset/status")
async def dataset_status(s: Settings = Depends(get_settings)):
    files = {n: (s.processed_dir / n).exists() for n in ("passages.jsonl", "questions.jsonl")}
    return {"files": files, "ingestion": indexing.read_status(s)}


@internal.post("/dataset/ingest")
async def ingest(bg: BackgroundTasks, recreate: bool = False, s: Settings = Depends(get_settings)):
    bg.add_task(indexing.build_index, s, recreate)
    return {"status": "started"}


@internal.get("/evaluation/results")
async def internal_results(s: Settings = Depends(get_settings)):
    return read_results(s)


_state = {"running": False}


async def _run(k: int, limit: int | None, gen: bool):
    _state["running"] = True
    try:
        await run_evaluation(get_rag(), k=k, limit=limit, with_generation=gen)
    finally:
        _state["running"] = False


@internal.post("/evaluation/run")
async def run_eval(bg: BackgroundTasks, k: int = 5, limit: int | None = None, with_generation: bool = False):
    if _state["running"]:
        return {"status": "already_running"}
    bg.add_task(_run, k, limit, with_generation)
    return {"status": "started"}
