
from pydantic import BaseModel, Field


class RAGRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Technical question to troubleshoot",
    )
