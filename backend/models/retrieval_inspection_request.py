from pydantic import BaseModel, Field

from backend.models.retrieval_config import RetrievalStrategy


class RetrievalInspectionRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    strategy: RetrievalStrategy = RetrievalStrategy.HYBRID
    top_k: int = Field(default=5, ge=1, le=50)
    candidate_k: int = Field(default=10, ge=1, le=100)