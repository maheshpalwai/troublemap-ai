
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.documents import Document

from backend.rag.retrieval.reranker import rerank_documents


def test_rerank_documents_sorts_by_score():
    documents = [
        Document(
            page_content="Redis cache troubleshooting.",
            metadata={"source": "redis.md"},
        ),
        Document(
            page_content="Kubernetes readiness probes.",
            metadata={"source": "deployment.md"},
        ),
    ]

    mock_model = MagicMock()
    mock_model.predict.return_value = [0.3, 0.9]

    with patch(
        "backend.rag.retrieval.reranker.get_reranker",
        return_value=mock_model,
    ):
        with patch(
            "backend.rag.retrieval.reranker.get_settings"
        ) as mock_settings:
            mock_settings.return_value.reranking_top_k = 5

            results = rerank_documents(
                "Why is the API returning 503?",
                documents,
            )

    assert len(results) == 2
    assert results[0].metadata["source"] == "deployment.md"
    assert results[0].metadata["reranking_score"] == 0.9


def test_rerank_documents_respects_top_k():
    documents = [
        Document(page_content=f"Document {index}")
        for index in range(3)
    ]

    mock_model = MagicMock()
    mock_model.predict.return_value = [0.5, 0.9, 0.7]

    with patch(
        "backend.rag.retrieval.reranker.get_reranker",
        return_value=mock_model,
    ):
        with patch(
            "backend.rag.retrieval.reranker.get_settings"
        ) as mock_settings:
            mock_settings.return_value.reranking_top_k = 5

            results = rerank_documents(
                "test query",
                documents,
                top_k=2,
            )

    assert len(results) == 2


def test_rerank_documents_empty_input():
    with patch(
        "backend.rag.retrieval.reranker.get_settings"
    ):
        assert rerank_documents("test query", []) == []


def test_rerank_rejects_empty_query():
    with pytest.raises(ValueError):
        rerank_documents(" ", [])
