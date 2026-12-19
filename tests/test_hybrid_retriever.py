
from langchain_core.documents import Document

from backend.rag.retrieval.hybrid_retriever import (
    reciprocal_rank_fusion,
)


def test_rrf_combines_rankings():
    document_a = Document(
        page_content="Kubernetes readiness probes.",
        metadata={"source": "deployment.md"},
    )

    document_b = Document(
        page_content="PostgreSQL connection pool.",
        metadata={"source": "database.md"},
    )

    document_c = Document(
        page_content="JWT authentication failures.",
        metadata={"source": "auth.md"},
    )

    results = reciprocal_rank_fusion(
        [
            [document_a, document_b],
            [document_b, document_c],
        ]
    )

    assert len(results) == 3
    assert results[0].page_content == document_b.page_content


def test_rrf_prefers_document_found_by_both_retrievers():
    document = Document(
        page_content="API deployment troubleshooting.",
        metadata={"source": "deployment.md"},
    )

    results = reciprocal_rank_fusion(
        [
            [document],
            [document],
        ]
    )

    assert len(results) == 1
    assert results[0].metadata["rrf_score"] > 0


def test_rrf_returns_empty_for_empty_results():
    assert reciprocal_rank_fusion([[], []]) == []
