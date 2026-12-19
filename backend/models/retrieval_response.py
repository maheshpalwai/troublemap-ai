
from pydantic import BaseModel


class RetrievedChunk(BaseModel):
    rank: int
    source: str
    page_number: int | None = None
    chunk_index: int | None = None
    retrieval_score: float | None = None
    rrf_score: float | None = None
    reranking_score: float | None = None
    excerpt: str


class RetrievalStage(BaseModel):
    stage_name: str
    total_results: int
    results: list[RetrievedChunk]


class RetrievalInspectionResponse(BaseModel):
    query: str
    stages: list[RetrievalStage]
