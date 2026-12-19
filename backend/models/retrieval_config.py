
from enum import Enum

from pydantic import BaseModel, Field


class RetrievalStrategy(str, Enum):
    DENSE = "dense"
    BM25 = "bm25"
    HYBRID = "hybrid"
    RERANKED = "reranked"


class RetrievalConfig(BaseModel):
    strategy: RetrievalStrategy = RetrievalStrategy.HYBRID
    top_k: int = Field(default=5, ge=1, le=50)
    candidate_k: int = Field(default=10, ge=1, le=100)
