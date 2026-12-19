from backend.core.config import get_settings
from backend.core.vector_store import get_qdrant_client
from backend.models.document_list_response import (
    DocumentListResponse,
    DocumentSummary,
)
from qdrant_client import models


def list_indexed_documents() -> DocumentListResponse:
    settings = get_settings()
    client = get_qdrant_client()

    if not client.collection_exists(settings.qdrant_collection):
        return DocumentListResponse(
            total_documents=0,
            documents=[],
        )

    document_map = {}
    offset = None

    while True:
        points, offset = client.scroll(
            collection_name=settings.qdrant_collection,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )

        for point in points:
            payload = point.payload or {}
            document_id = payload.get("document_id")

            if not document_id:
                continue

            if document_id not in document_map:
                document_map[document_id] = {
                    "document_id": document_id,
                    "filename": payload.get("source", "Unknown"),
                    "file_type": payload.get("file_type", "unknown"),
                    "total_chunks": 0,
                }

            document_map[document_id]["total_chunks"] += 1

        if offset is None:
            break

    documents = [
        DocumentSummary(**document)
        for document in document_map.values()
    ]

    documents.sort(key=lambda document: document.filename.lower())

    return DocumentListResponse(
        total_documents=len(documents),
        documents=documents,
    )


def delete_indexed_document(document_id: str) -> dict:
    settings = get_settings()
    client = get_qdrant_client()

    if not client.collection_exists(settings.qdrant_collection):
        raise ValueError("Knowledge base collection does not exist.")

    document_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="document_id",
                match=models.MatchValue(value=document_id),
            )
        ]
    )

    result = client.count(
        collection_name=settings.qdrant_collection,
        count_filter=document_filter,
        exact=True,
    )

    if result.count == 0:
        raise LookupError("Document not found in the knowledge base.")

    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=models.FilterSelector(
            filter=document_filter,
        ),
        wait=True,
    )

    return {
        "document_id": document_id,
        "deleted_chunks": result.count,
        "status": "deleted",
    }