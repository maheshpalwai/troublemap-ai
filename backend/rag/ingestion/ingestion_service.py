
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import models

from backend.core.config import get_settings
from backend.core.vector_store import (
    create_collection,
    get_qdrant_client,
)
from backend.rag.ingestion.document_loader import load_document
from backend.rag.ingestion.chunking_service import split_documents
from backend.rag.ingestion.embedding_service import (
    generate_embeddings,
    get_embedding_dimension,
)


from backend.rag.ingestion.document_metadata import extract_document_code


def ingest_document(file_path: str,display_name: str | None = None,) -> dict:
    path = Path(file_path)

    # 1. Load and extract document content.
    documents = load_document(str(path))


    # Create a stable ID for this document.
    document_id = str(
        uuid5(NAMESPACE_URL, str(path.resolve()))
    )

    document_code = extract_document_code(documents)

    # 2. Add document-level metadata.
    for document in documents:
        document.metadata["document_id"] = document_id
        document.metadata["source"] = display_name or path.name
        if document_code:
            document.metadata["document_code"] = document_code

    # 3. Split documents into chunks.
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No chunks generated from the document.")

    # 4. Generate embeddings for all chunks.
    embeddings = generate_embeddings(
        [chunk.page_content for chunk in chunks]
    )

    if len(embeddings) != len(chunks):
        raise RuntimeError("Embedding count does not match chunk count.")

    # 5. Connect to Qdrant and ensure collection exists.
    settings = get_settings()
    client = get_qdrant_client()

    create_collection(
        client,
        settings.qdrant_collection,
        get_embedding_dimension(),
    )

    # 6. Remove previously indexed chunks for this document.
    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(value=document_id),
                    )
                ]
            )
        ),
        wait=True,
    )

    # 7. Prepare Qdrant points.
    points = []

    for index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):
        point_id = str(
            uuid5(
                NAMESPACE_URL,
                f"{document_id}:{index}:{chunk.page_content}",
            )
        )

        payload = {
            "page_content": chunk.page_content,
            **chunk.metadata,
        }

        points.append(
            models.PointStruct(
                id=point_id,
                vector={"dense": embedding},
                payload=payload,
            )
        )

    # 8. Store the points in Qdrant.
    client.upsert(
        collection_name=settings.qdrant_collection,
        points=points,
        wait=True,
    )

    return {
        "document_id": document_id,
        "source": path.name,
        "total_chunks": len(chunks),
        "total_embeddings": len(embeddings),
        "status": "indexed",
    }
