
from pydantic import BaseModel


class SourceReference(BaseModel):
    source: str
    page_number: int | None = None
    chunk_index: int | None = None
    retrieval_score: float | None = None
    rrf_score: float | None = None
    reranking_score: float | None = None
    excerpt: str


class RAGResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceReference]
    retrieval_count: int
    retrieval_time_ms: float
    generation_time_ms: float
    total_time_ms: float
