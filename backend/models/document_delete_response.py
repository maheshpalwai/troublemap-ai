from pydantic import BaseModel


class DocumentDeleteResponse(BaseModel):
    document_id: str
    deleted_chunks: int
    status: str