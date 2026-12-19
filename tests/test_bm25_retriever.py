
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.documents import Document

from backend.rag.retrieval.bm25_retriever import (
    tokenize,
    bm25_search,
)


def test_tokenize_preserves_technical_terms():
    tokens = tokenize("NEX-DB-104 /api/v1/health DATABASE_URL")

    assert "nex-db-104" in tokens
    assert "/api/v1/health" in tokens
    assert "database_url" in tokens


def test_bm25_search_returns_relevant_documents():
    documents = [
        Document(
            page_content="PostgreSQL connection pool saturation causes API timeouts.",
            metadata={"source": "database_guide.md"},
        ),
        Document(
            page_content="JWT signing key rotation can cause authentication failures.",
            metadata={"source": "auth_guide.md"},
        ),
    ]

    mock_index = MagicMock()
    mock_index.get_scores.return_value = [2.5, 0.0]

    with patch(
        "backend.rag.retrieval.bm25_retriever.build_bm25_index",
        return_value=(mock_index, documents),
    ):
        with patch(
            "backend.rag.retrieval.bm25_retriever.get_settings"
        ) as mock_settings:
            mock_settings.return_value.retrieval_top_k = 10

            results = bm25_search("PostgreSQL connection pool")

    assert len(results) == 1
    assert results[0].metadata["source"] == "database_guide.md"
    assert results[0].metadata["retrieval_score"] == 2.5


def test_bm25_search_rejects_empty_query():
    with pytest.raises(ValueError):
        bm25_search("")


def test_bm25_search_returns_empty_for_no_matching_terms():
    documents = [
        Document(page_content="PostgreSQL connection pool saturation.")
    ]

    mock_index = MagicMock()
    mock_index.get_scores.return_value = [0.0]

    with patch(
        "backend.rag.retrieval.bm25_retriever.build_bm25_index",
        return_value=(mock_index, documents),
    ):
        with patch(
            "backend.rag.retrieval.bm25_retriever.get_settings"
        ) as mock_settings:
            mock_settings.return_value.retrieval_top_k = 10

            results = bm25_search("unrelatedterm")

    assert results == []
