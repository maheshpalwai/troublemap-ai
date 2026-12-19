from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    total_chunks: int
    total_embeddings: int
    status: str