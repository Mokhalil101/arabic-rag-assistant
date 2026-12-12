from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class AskRequest(BaseModel):
    conversation_id: str | None = Field(default=None, max_length=64)
    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("question must not be empty")
        return v


class Source(BaseModel):
    label: str
    passage_id: str
    document_id: str | None = None
    source: str = "ArabicRAGB"
    content: str
    rank: int
    reranker_score: float | None = None
    rrf_score: float | None = None
    cited: bool = False
    metadata: dict[str, Any] = {}


class AskResponse(BaseModel):
    conversation_id: str
    answer: str
    sources: list[Source]
    status: Literal["success", "insufficient_context"]
    pipeline: dict[str, Any] = {}


class RetrieveRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    mode: Literal["dense", "hybrid", "hybrid_rerank"] = "hybrid_rerank"
