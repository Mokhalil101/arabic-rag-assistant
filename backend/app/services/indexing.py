"""Idempotent indexing of data/processed/passages.jsonl into Qdrant."""
import json
import time
from datetime import datetime, timezone

from qdrant_client import models

from ..core.config import Settings
from .dense_retriever import make_client, point_id
from .embedding_service import EmbeddingService
from .passage_store import PassageStore
from .preprocessing import light_normalize


def _write_status(s: Settings, status: dict) -> None:
    s.processed_dir.mkdir(parents=True, exist_ok=True)
    (s.processed_dir / "ingestion_status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def read_status(s: Settings) -> dict:
    p = s.processed_dir / "ingestion_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"status": "never_run"}


def build_index(s: Settings, recreate: bool = False, batch_size: int = 64) -> dict:
    store = PassageStore(s.processed_dir / "passages.jsonl")
    passages = store.all()
    status = {
        "dataset_name": "ArabicRAGB",
        "status": "running",
        "total_records": len(passages),
        "processed_records": 0,
        "failed_records": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }
    _write_status(s, status)
    try:
        if not passages:
            raise RuntimeError("passages.jsonl is empty or missing - run scripts/prepare_dataset.py first")
        client = make_client(s)
        emb = EmbeddingService(s.embedding_model)
        if recreate and client.collection_exists(s.qdrant_collection):
            client.delete_collection(s.qdrant_collection)
        if not client.collection_exists(s.qdrant_collection):
            client.create_collection(
                s.qdrant_collection,
                vectors_config=models.VectorParams(size=emb.dim, distance=models.Distance.COSINE),
            )
        for i in range(0, len(passages), batch_size):
            batch = passages[i : i + batch_size]
            try:
                vecs = emb.embed_passages([light_normalize(p["content"]) for p in batch])
                client.upsert(
                    s.qdrant_collection,
                    points=[
                        models.PointStruct(
                            id=point_id(p["passage_id"]),
                            vector=v.tolist(),
                            payload={
                                "passage_id": p["passage_id"],
                                "document_id": p.get("document_id"),
                                "source": p.get("source", "ArabicRAGB"),
                                "language_variant": p.get("language_variant"),
                                "content": p["content"],
                            },
                        )
                        for p, v in zip(batch, vecs)
                    ],
                )
                status["processed_records"] += len(batch)
            except Exception:
                status["failed_records"] += len(batch)
            _write_status(s, status)
        status["status"] = "completed" if status["failed_records"] == 0 else "completed_with_errors"
    except Exception as e:
        status["status"] = "failed"
        status["error"] = str(e)
    status["completed_at"] = datetime.now(timezone.utc).isoformat()
    _write_status(s, status)
    return status
