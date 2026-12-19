
from backend.models.retrieval_config import RetrievalConfig
from backend.models.retrieval_inspection_request import (
    RetrievalInspectionRequest,
)
from backend.models.retrieval_response import (
    RetrievedChunk,
    RetrievalStage,
    RetrievalInspectionResponse,
)
from backend.rag.retrieval.retrieval_service import run_retrieval


STAGE_NAMES = {
    "dense": "Dense Retrieval",
    "bm25": "BM25 Keyword Retrieval",
    "hybrid": "Hybrid Retrieval (RRF)",
    "reranked": "Cross-Encoder Reranking",
    "selected": "Selected Results",
}


def build_retrieved_chunks(documents: list) -> list[RetrievedChunk]:
    results = []

    for rank, document in enumerate(documents, start=1):
        metadata = document.metadata

        results.append(
            RetrievedChunk(
                rank=rank,
                source=metadata.get("source", "Unknown"),
                page_number=metadata.get("page_number"),
                chunk_index=metadata.get("chunk_index"),
                retrieval_score=metadata.get("retrieval_score"),
                rrf_score=metadata.get("rrf_score"),
                reranking_score=metadata.get("reranking_score"),
                excerpt=document.page_content[:500],
            )
        )

    return results


def inspect_retrieval_pipeline(
    request: RetrievalInspectionRequest,
) -> RetrievalInspectionResponse:
    config = RetrievalConfig(
        strategy=request.strategy,
        top_k=request.top_k,
        candidate_k=request.candidate_k,
    )

    retrieval_results = run_retrieval(
        request.query,
        config,
    )

    stages = []

    for stage_key, stage_name in STAGE_NAMES.items():
        documents = retrieval_results.get(stage_key, [])

        stages.append(
            RetrievalStage(
                stage_name=stage_name,
                total_results=len(documents),
                results=build_retrieved_chunks(documents),
            )
        )

    return RetrievalInspectionResponse(
        query=request.query,
        stages=stages,
    )
