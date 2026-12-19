
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.models.rag_request import RAGRequest
from backend.models.rag_response import RAGResponse
from backend.models.document_response import DocumentUploadResponse
from backend.models.document_list_response import DocumentListResponse
from backend.models.document_delete_response import DocumentDeleteResponse
from backend.models.retrieval_response import RetrievalInspectionResponse
from backend.models.retrieval_inspection_request import (
    RetrievalInspectionRequest,
)

from backend.rag.rag_pipeline import ask_troublemap
from backend.rag.ingestion.ingestion_service import ingest_document
from backend.rag.ingestion.document_service import (
    list_indexed_documents,
    delete_indexed_document,
)
from backend.rag.retrieval.retrieval_inspector import (
    inspect_retrieval_pipeline,
)


router = APIRouter(
    prefix="/api/v1",
    tags=["TroubleMap"],
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS_DIR = PROJECT_ROOT / "data" / "documents"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/ask", response_model=RAGResponse)
def ask_question(request: RAGRequest):
    try:
        return ask_troublemap(request.question)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing your question.",
        )


@router.post(
    "/documents/upload",
    response_model=DocumentUploadResponse,
)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required.",
        )

    original_filename = Path(file.filename).name
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload PDF, DOCX, TXT, or MD.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit.",
        )

    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

    document_id = str(uuid4())
    file_path = DOCUMENTS_DIR / f"{document_id}{extension}"

    try:
        file_path.write_bytes(content)

        result = ingest_document(
            str(file_path),
            display_name=original_filename,
        )

        return DocumentUploadResponse(
            document_id=result["document_id"],
            filename=original_filename,
            total_chunks=result["total_chunks"],
            total_embeddings=result["total_embeddings"],
            status="indexed",
        )

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document upload failed: {str(error)}",
        )


@router.get(
    "/documents",
    response_model=DocumentListResponse,
)
def get_documents():
    try:
        return list_indexed_documents()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve documents: {str(error)}",
        )


@router.delete(
    "/documents/{document_id}",
    response_model=DocumentDeleteResponse,
)
def delete_document(document_id: str):
    try:
        return delete_indexed_document(document_id)

    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {str(error)}",
        )


@router.post(
    "/retrieval/inspect",
    response_model=RetrievalInspectionResponse,
)
def inspect_retrieval(request: RetrievalInspectionRequest):
    try:
        return inspect_retrieval_pipeline(request)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Retrieval inspection failed: {str(error)}",
        )
