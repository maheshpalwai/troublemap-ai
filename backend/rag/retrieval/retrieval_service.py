
from langchain_core.documents import Document

from backend.core.config import get_settings
from backend.models.retrieval_config import (
    RetrievalConfig,
    RetrievalStrategy,
)
from backend.rag.retrieval.dense_retriever import dense_search
from backend.rag.retrieval.bm25_retriever import bm25_search
from backend.rag.retrieval.hybrid_retriever import reciprocal_rank_fusion
from backend.rag.retrieval.reranker import rerank_documents


def run_retrieval(
    query: str,
    config: RetrievalConfig | None = None,
) -> dict[str, list[Document]]:
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    settings = get_settings()

    if config is None:
        config = RetrievalConfig(
            strategy=RetrievalStrategy.RERANKED,
            top_k=settings.reranking_top_k,
            candidate_k=settings.retrieval_top_k,
        )

    strategy = config.strategy
    candidate_k = config.candidate_k

    stages = {
        "dense": [],
        "bm25": [],
        "hybrid": [],
        "reranked": [],
    }

    if strategy in {
        RetrievalStrategy.DENSE,
        RetrievalStrategy.HYBRID,
        RetrievalStrategy.RERANKED,
    }:
        stages["dense"] = dense_search(
            query,
            top_k=candidate_k,
        )

    if strategy in {
        RetrievalStrategy.BM25,
        RetrievalStrategy.HYBRID,
        RetrievalStrategy.RERANKED,
    }:
        stages["bm25"] = bm25_search(
            query,
            top_k=candidate_k,
        )

    if strategy == RetrievalStrategy.DENSE:
        results = stages["dense"]

    elif strategy == RetrievalStrategy.BM25:
        results = stages["bm25"]

    elif strategy in {
        RetrievalStrategy.HYBRID,
        RetrievalStrategy.RERANKED,
    }:
        stages["hybrid"] = reciprocal_rank_fusion(
            [stages["dense"], stages["bm25"]]
        )[:candidate_k]

        if strategy == RetrievalStrategy.RERANKED:
            stages["reranked"] = rerank_documents(
                query,
                stages["hybrid"],
                top_k=config.top_k,
            )
            results = stages["reranked"]
        else:
            results = stages["hybrid"]

    else:
        raise ValueError(f"Unsupported retrieval strategy: {strategy}")

    stages["selected"] = results[:config.top_k]

    return stages


def retrieve_documents(query: str) -> list[Document]:
    settings = get_settings()

    config = RetrievalConfig(
        strategy=RetrievalStrategy.HYBRID,
        top_k=settings.reranking_top_k,
        candidate_k=settings.retrieval_top_k,
    )

    stages = run_retrieval(query, config)

    return stages["selected"]
