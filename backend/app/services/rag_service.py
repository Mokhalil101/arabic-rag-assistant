import asyncio
import logging
import time
from functools import lru_cache

from ..core.config import Settings, get_settings
from .bm25_retriever import BM25Retriever
from .citation_service import validate_citations
from .dense_retriever import DenseRetriever
from .embedding_service import EmbeddingService
from .hybrid_retriever import rrf_fuse
from .llm_service import LLMService
from .passage_store import PassageStore
from .preprocessing import light_normalize
from .prompt_service import INSUFFICIENT_PHRASE, SYSTEM_PROMPT, build_user_prompt
from .reranker_service import RerankerService

log = logging.getLogger("rag")


class RetrievalError(Exception):
    pass


class RAGService:
    def __init__(self, s: Settings):
        self.s = s
        self.store = PassageStore(s.processed_dir / "passages.jsonl")
        self.embedder = EmbeddingService(s.embedding_model)
        self.dense = DenseRetriever(s, self.embedder)
        self.bm25 = BM25Retriever(self.store)
        self.reranker = RerankerService(s.reranker_model)
        self.llm = LLMService(s)

    # ---------- retrieval (blocking; run in a thread) ----------
    def _passages(self, scored: list[tuple[str, float]], score_key: str) -> list[dict]:
        out = []
        for pid, sc in scored:
            p = self.store.get(pid)
            if p:  # citation integrity: only ids that exist in the corpus
                item = dict(p)
                item[score_key] = sc
                out.append(item)
        return out

    def retrieve(self, query: str, mode: str = "hybrid_rerank") -> tuple[list[dict], dict]:
        """Returns the FULL ranked candidate list for `mode` (callers slice top-K)."""
        info: dict = {"mode": mode, "fallbacks": [], "timings_ms": {}}
        t0 = time.perf_counter()
        try:
            dense_hits = self.dense.search(query, self.s.dense_k)
        except Exception as e:
            log.exception("dense retrieval failed")
            raise RetrievalError("dense retrieval failed") from e
        info["timings_ms"]["dense"] = round((time.perf_counter() - t0) * 1000)
        if mode == "dense":
            return self._passages(dense_hits, "dense_score"), info

        t1 = time.perf_counter()
        bm25_hits = self.bm25.search(query, self.s.bm25_k)
        info["timings_ms"]["bm25"] = round((time.perf_counter() - t1) * 1000)
        fused = rrf_fuse(
            {"dense": [i for i, _ in dense_hits], "bm25": [i for i, _ in bm25_hits]}, self.s.rrf_k
        )[: self.s.hybrid_pool]
        pool = self._passages(fused, "rrf_score")
        info["candidate_pool"] = len(pool)
        if mode == "hybrid":
            return pool, info

        t2 = time.perf_counter()
        try:
            ranked = self.reranker.rerank(query, pool)
        except Exception as e:
            log.exception("reranker failed")
            if not self.s.reranker_fallback:
                raise RetrievalError("reranker unavailable") from e
            info["fallbacks"].append("reranker_unavailable: RRF order used")  # explicitly recorded
            ranked = pool
        info["timings_ms"]["rerank"] = round((time.perf_counter() - t2) * 1000)
        return ranked, info

    # ---------- generation ----------
    def _context(self, ranked: list[dict]) -> list[dict]:
        ctx = []
        for i, p in enumerate(ranked[: self.s.final_k], start=1):
            q = dict(p)
            q["label"] = f"S{i}"
            q["rank"] = i
            q["content"] = p["content"][: self.s.max_passage_chars]
            ctx.append(q)
        return ctx

    async def answer_from_context(self, question: str, ctx: list[dict]) -> tuple[str, list[dict], str]:
        raw = await self.llm.generate(SYSTEM_PROMPT, build_user_prompt(question, ctx))
        label_map = {p["label"]: p for p in ctx}
        answer, used = validate_citations(raw, label_map)
        status = "insufficient_context" if INSUFFICIENT_PHRASE in answer else "success"
        sources = []
        for p in sorted(ctx, key=lambda x: (x["label"] not in used, x["rank"])):
            sources.append(
                {
                    "label": p["label"],
                    "passage_id": p["passage_id"],
                    "document_id": p.get("document_id"),
                    "source": p.get("source", "ArabicRAGB"),
                    "content": p["content"],
                    "rank": p["rank"],
                    "reranker_score": p.get("reranker_score"),
                    "rrf_score": p.get("rrf_score"),
                    "cited": p["label"] in used and status == "success",
                    "metadata": {
                        k: v
                        for k, v in {"language_variant": p.get("language_variant"), **(p.get("metadata") or {})}.items()
                        if v is not None
                    },
                }
            )
        return answer, sources, status

    async def ask(self, question: str) -> dict:
        q = light_normalize(question)
        ranked, info = await asyncio.to_thread(self.retrieve, q, "hybrid_rerank")
        ctx = self._context(ranked)
        if not ctx:
            return {
                "answer": f"{INSUFFICIENT_PHRASE} في المصادر المتاحة للإجابة عن هذا السؤال.",
                "sources": [],
                "status": "insufficient_context",
                "pipeline": info,
            }
        t = time.perf_counter()
        answer, sources, status = await self.answer_from_context(q, ctx)
        info["timings_ms"]["llm"] = round((time.perf_counter() - t) * 1000)
        return {"answer": answer, "sources": sources, "status": status, "pipeline": info}

    def readiness(self) -> dict:
        return {
            "passages_loaded": len(self.store),
            "qdrant_collection": self.dense.ready(),
            "llm_configured": bool(self.s.llm_api_key),
        }


@lru_cache
def get_rag() -> RAGService:
    return RAGService(get_settings())
