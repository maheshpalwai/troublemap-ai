
from langchain_core.documents import Document

from backend.core.config import get_settings
from backend.rag.retrieval.dense_retriever import dense_search
from backend.rag.retrieval.bm25_retriever import bm25_search


def reciprocal_rank_fusion(
    result_lists: list[list[Document]],
    k: int = 60,
) -> list[Document]:
    fused_results = {}

    for results in result_lists:
        for rank, document in enumerate(results, start=1):
            key = (
                document.metadata.get("document_id", ""),
                document.metadata.get("chunk_index", -1),
                document.metadata.get("source", ""),
                document.page_content,
            )

            if key not in fused_results:
                fused_results[key] = {
                    "document": document,
                    "score": 0.0,
                    "retrievers": [],
                }

            fused_results[key]["score"] += 1 / (k + rank)


    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["score"],
        reverse=True,
    )

    final_results = []

    for item in ranked_results:
        document = item["document"]

        metadata = {
            **document.metadata,
            "rrf_score": item["score"],
        }

        final_results.append(
            Document(
                page_content=document.page_content,
                metadata=metadata,
            )
        )

    return final_results


def hybrid_search(
    query: str,
    top_k: int | None = None,
) -> list[Document]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    settings = get_settings()
    retrieval_limit = top_k or settings.retrieval_top_k

    dense_results = dense_search(
        query,
        top_k=retrieval_limit,
    )

    bm25_results = bm25_search(
        query,
        top_k=retrieval_limit,
    )

    fused_results = reciprocal_rank_fusion(
        [dense_results, bm25_results]
    )

    return fused_results[:retrieval_limit]
