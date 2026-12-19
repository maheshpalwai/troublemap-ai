
from langchain_core.documents import Document

from backend.core.config import get_settings
from backend.core.vector_store import get_qdrant_client
from backend.rag.ingestion.embedding_service import generate_embeddings


def dense_search(
    query: str,
    top_k: int | None = None,
) -> list[Document]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    settings = get_settings()
    client = get_qdrant_client()

    if not client.collection_exists(settings.qdrant_collection):
        raise ValueError("Knowledge base collection does not exist.")

    # Convert the user query into an embedding.
    query_vector = generate_embeddings([query])[0]

    # Search Qdrant using the dense vector.
    results = client.query_points(
        collection_name=settings.qdrant_collection,
        query=query_vector,
        using="dense",
        limit=top_k or settings.retrieval_top_k,
        with_payload=True,
    )

    documents = []

    for point in results.points:
        payload = point.payload or {}
        page_content = payload.get("page_content", "")

        if not page_content:
            continue

        metadata = {
            key: value
            for key, value in payload.items()
            if key != "page_content"
        }

        metadata["retrieval_score"] = float(point.score)

        documents.append(
            Document(
                page_content=page_content,
                metadata=metadata,
            )
        )

    return documents
