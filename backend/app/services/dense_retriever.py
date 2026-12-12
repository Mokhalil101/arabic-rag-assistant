import uuid
from pathlib import Path
from qdrant_client import QdrantClient

from ..core.config import Settings
from .embedding_service import EmbeddingService


def point_id(passage_id: str) -> str:
    """Deterministic Qdrant id -> idempotent ingestion."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, passage_id))


def make_client(s: Settings) -> QdrantClient:
    # QDRANT_URL=local -> embedded Qdrant, no Docker needed
    if s.qdrant_url.strip().lower() in ("", "local"):
        return QdrantClient(path=str(Path(s.data_dir) / "qdrant_local"))
    return QdrantClient(url=s.qdrant_url, api_key=s.qdrant_api_key or None, timeout=30)


class DenseRetriever:
    def __init__(self, settings: Settings, embedder: EmbeddingService):
        self.s = settings
        self.embedder = embedder
        self.client = make_client(settings)

    def ready(self) -> bool:
        try:
            return self.client.collection_exists(self.s.qdrant_collection)
        except Exception:
            return False

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        vec = self.embedder.embed_query(query)
        res = self.client.query_points(
            collection_name=self.s.qdrant_collection, query=vec, limit=k, with_payload=True
        ).points
        return [(p.payload["passage_id"], float(p.score)) for p in res]
