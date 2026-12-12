import uuid

from fastapi import APIRouter, Depends, HTTPException

from ...schemas.chat import AskRequest, AskResponse, RetrieveRequest
from ...services.llm_service import LLMError
from ...services.rag_service import RAGService, RetrievalError, get_rag
from ...services.preprocessing import light_normalize
from ...core.config import Settings, get_settings
from ..deps import rate_limit

import asyncio

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=AskResponse, dependencies=[Depends(rate_limit)])
async def ask(req: AskRequest, rag: RAGService = Depends(get_rag)):
    try:
        res = await rag.ask(req.question)
    except RetrievalError:
        raise HTTPException(503, "تعذّر استرجاع المقاطع حالياً. حاول مرة أخرى لاحقاً.")
    except LLMError:
        raise HTTPException(502, "تعذّر توليد الإجابة حالياً. حاول مرة أخرى لاحقاً.")
    return AskResponse(conversation_id=req.conversation_id or uuid.uuid4().hex, **res)


@router.post("/retrieve", dependencies=[Depends(rate_limit)])
async def retrieve(req: RetrieveRequest, rag: RAGService = Depends(get_rag), s: Settings = Depends(get_settings)):
    if not s.enable_retrieve_endpoint:
        raise HTTPException(404, "Not found")
    try:
        ranked, info = await asyncio.to_thread(rag.retrieve, light_normalize(req.question), req.mode)
    except RetrievalError:
        raise HTTPException(503, "retrieval failed")
    return {"pipeline": info, "results": [
        {"passage_id": p["passage_id"], "content": p["content"][:300],
         **{k: p[k] for k in ("dense_score", "rrf_score", "reranker_score") if k in p}} for p in ranked[: s.final_k * 2]
    ]}


@router.get("/health")
async def chat_health(rag: RAGService = Depends(get_rag)):
    r = rag.readiness()
    return {"status": "ok" if all(r.values()) else "degraded", **r}
