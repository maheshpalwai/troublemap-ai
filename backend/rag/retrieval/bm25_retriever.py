
import re

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

from backend.core.config import get_settings
from backend.core.vector_store import get_qdrant_client


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_./-]+", text.lower())


def build_bm25_index() -> tuple[BM25Okapi, list[Document]]:
    settings = get_settings()
    client = get_qdrant_client()

    if not client.collection_exists(settings.qdrant_collection):
        raise ValueError("Knowledge base collection does not exist.")

    documents = []
    offset = None

    # Retrieve all indexed chunks from Qdrant.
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
            content = payload.get("page_content", "")

            if not content:
                continue

            metadata = {
                key: value
                for key, value in payload.items()
                if key != "page_content"
            }

            documents.append(
                Document(
                    page_content=content,
                    metadata=metadata,
                )
            )

        if offset is None:
            break

    if not documents:
        raise ValueError("No indexed documents found.")

    tokenized_documents = [
        tokenize(document.page_content)
        for document in documents
    ]

    index = BM25Okapi(tokenized_documents)

    return index, documents


def bm25_search(
    query: str,
    top_k: int | None = None,
) -> list[Document]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    settings = get_settings()
    index, documents = build_bm25_index()

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = index.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True,
    )

    results = []

    for index_position in ranked_indices:
        score = float(scores[index_position])

        if score <= 0:
            continue

        document = documents[index_position]

        result = Document(
            page_content=document.page_content,
            metadata={
                **document.metadata,
                "retrieval_score": score,
            },
        )

        results.append(result)

        if len(results) >= (top_k or settings.retrieval_top_k):
            break

    return results
