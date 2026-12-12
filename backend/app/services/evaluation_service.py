"""Compares: dense | hybrid | hybrid_rerank. Writes data/evaluation/results.json (real measurements only)."""
import json
import re
from datetime import datetime, timezone

from ..core.config import Settings
from . import metrics as M
from .rag_service import RAGService

CONFIGS = ["dense", "hybrid", "hybrid_rerank"]
JUDGE_SYSTEM = "You are a strict evaluator. Reply with JSON only."


def results_path(s: Settings):
    return s.evaluation_dir / "results.json"


def read_results(s: Settings) -> dict:
    p = results_path(s)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"available": False}


def load_queries(s: Settings, split: str = "eval") -> list[dict]:
    p = s.processed_dir / "questions.jsonl"
    if not p.exists():
        return []
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if r.get("evaluation_split") == split and r.get("relevant_passage_ids")]


def _avg(xs: list[float]) -> float:
    return round(sum(xs) / len(xs), 4) if xs else 0.0


async def _judge(rag: RAGService, prompt: str) -> float | None:
    try:
        raw = await rag.llm.generate(JUDGE_SYSTEM, prompt)
        m = re.search(r"\{.*\}", raw, re.S)
        return max(0.0, min(1.0, float(json.loads(m.group(0))["score"]))) if m else None
    except Exception:
        return None


async def run_evaluation(rag: RAGService, k: int = 5, limit: int | None = None, with_generation: bool = False) -> dict:
    import asyncio

    s = rag.s
    queries = load_queries(s)[:limit] if limit else load_queries(s)
    if not queries:
        raise RuntimeError("No evaluation queries found (data/processed/questions.jsonl, split=eval)")
    out = {
        "available": True,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "num_queries": len(queries),
        "k": k,
        "final_k": s.final_k,
        "embedding_model": s.embedding_model,
        "reranker_model": s.reranker_model,
        "llm_model": s.llm_model if with_generation else None,
        "configs": {},
    }
    for cfg in CONFIGS:
        acc: dict[str, list[float]] = {x: [] for x in
            ["recall", "precision", "mrr", "ndcg", "context_precision", "context_recall", "faithfulness", "answer_relevancy"]}
        for q in queries:
            rel = set(q["relevant_passage_ids"])
            ranked, _ = await asyncio.to_thread(rag.retrieve, q["query_text"], cfg)
            ids = [p["passage_id"] for p in ranked]
            acc["recall"].append(M.recall_at_k(ids, rel, k))
            acc["precision"].append(M.precision_at_k(ids, rel, k))
            acc["mrr"].append(M.mrr(ids, rel))
            acc["ndcg"].append(M.ndcg_at_k(ids, rel, k))
            ctx_ids = ids[: s.final_k]
            acc["context_precision"].append(M.context_precision(ctx_ids, rel))
            acc["context_recall"].append(M.context_recall(ctx_ids, rel))
            if with_generation:
                ctx = rag._context(ranked)
                ans, _, _ = await rag.answer_from_context(q["query_text"], ctx)
                ctx_text = "\n".join(p["content"] for p in ctx)
                f = await _judge(rag, f'Context:\n{ctx_text}\n\nAnswer:\n{ans}\n\nScore 0-1: fraction of answer claims supported by the context. JSON: {{"score": x}}')
                r = await _judge(rag, f'Question:\n{q["query_text"]}\n\nAnswer:\n{ans}\n\nScore 0-1: how directly the answer addresses the question. JSON: {{"score": x}}')
                if f is not None:
                    acc["faithfulness"].append(f)
                if r is not None:
                    acc["answer_relevancy"].append(r)
        out["configs"][cfg] = {
            "retrieval": {
                f"recall@{k}": _avg(acc["recall"]),
                f"precision@{k}": _avg(acc["precision"]),
                "mrr": _avg(acc["mrr"]),
                f"ndcg@{k}": _avg(acc["ndcg"]),
                "context_precision": _avg(acc["context_precision"]),
                "context_recall": _avg(acc["context_recall"]),
            },
            "generation": {
                "faithfulness": _avg(acc["faithfulness"]),
                "answer_relevancy": _avg(acc["answer_relevancy"]),
            } if with_generation else None,
        }
    s.evaluation_dir.mkdir(parents=True, exist_ok=True)
    results_path(s).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out
