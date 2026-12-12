from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(Path(__file__).resolve().parents[2] / ".env"), extra="ignore")

    app_env: str = "development"
    app_secret_key: str = ""
    internal_token: str = ""

    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "arabic_passages"

    llm_provider: str = "openai"  # openai (compatible) | anthropic
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_timeout: float = 60.0

    embedding_model: str = "intfloat/multilingual-e5-base"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
    reranker_fallback: bool = True  # if True and reranker fails -> RRF order (recorded)

    cors_origins: str = "http://localhost:5173"
    rate_limit_per_minute: int = 20

    dense_k: int = 20
    bm25_k: int = 20
    hybrid_pool: int = 40
    final_k: int = 4
    rrf_k: int = 60
    max_question_chars: int = 1000
    max_passage_chars: int = 1500
    enable_retrieve_endpoint: bool = False

    data_dir: str = str(ROOT / "data")

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def processed_dir(self) -> Path:
        return Path(self.data_dir) / "processed"

    @property
    def evaluation_dir(self) -> Path:
        return Path(self.data_dir) / "evaluation"


@lru_cache
def get_settings() -> Settings:
    return Settings()
