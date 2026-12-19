
from time import perf_counter

from backend.models.rag_response import (
    RAGResponse,
    SourceReference,
)
from backend.rag.retrieval.retrieval_service import retrieve_documents
from backend.rag.generation.llm_service import generate_answer


def ask_troublemap(query: str) -> RAGResponse:
    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    total_start = perf_counter()

    # Step 1: Retrieve relevant knowledge.
    retrieval_start = perf_counter()

    documents = retrieve_documents(query)

    retrieval_time = (
        perf_counter() - retrieval_start
    ) * 1000

    # Step 2: Generate an evidence-grounded answer.
    generation_start = perf_counter()

    answer = generate_answer(query, documents)

    generation_time = (
        perf_counter() - generation_start
    ) * 1000

    # Step 3: Prepare source references.
    sources = []

    for document in documents:
        metadata = document.metadata

        sources.append(
            SourceReference(
                source=metadata.get("source", "Unknown"),
                page_number=metadata.get("page_number"),
                chunk_index=metadata.get("chunk_index"),
                retrieval_score=metadata.get("retrieval_score"),
                rrf_score=metadata.get("rrf_score"),
                reranking_score=metadata.get("reranking_score"),
                excerpt=document.page_content[:500],
            )
        )

    total_time = (perf_counter() - total_start) * 1000

    return RAGResponse(
        question=query,
        answer=answer,
        sources=sources,
        retrieval_count=len(documents),
        retrieval_time_ms=round(retrieval_time, 2),
        generation_time_ms=round(generation_time, 2),
        total_time_ms=round(total_time, 2),
    )
