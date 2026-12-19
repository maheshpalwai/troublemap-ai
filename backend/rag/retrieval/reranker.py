
from functools import lru_cache

from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

from backend.core.config import get_settings


@lru_cache
def get_reranker() -> CrossEncoder:
    settings = get_settings()
    return CrossEncoder(settings.reranker_model)


def rerank_documents(
    query: str,
    documents: list[Document],
    top_k: int | None = None,
) -> list[Document]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not documents:
        return []

    settings = get_settings()

    reranker = get_reranker()

    # Create query-document pairs.
    pairs = [
        (query, document.page_content)
        for document in documents
    ]

    # Calculate relevance scores.
    scores = reranker.predict(
        pairs,
        show_progress_bar=False,
    )

    # Rank documents by cross-encoder score.
    ranked_documents = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True,
    )

    results = []

    for document, score in ranked_documents:
        results.append(
            Document(
                page_content=document.page_content,
                metadata={
                    **document.metadata,
                    "reranking_score": float(score),
                },
            )
        )

    return results[:top_k or settings.reranking_top_k]
