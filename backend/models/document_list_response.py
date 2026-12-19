from pydantic import BaseModel


class DocumentSummary(BaseModel):
    document_id: str
    filename: str
    file_type: str
    total_chunks: int


class DocumentListResponse(BaseModel):
    total_documents: int
    documents: list[DocumentSummary]