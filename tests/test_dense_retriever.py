
from unittest.mock import MagicMock, patch

import pytest

from backend.rag.retrieval.dense_retriever import dense_search


@patch("backend.rag.retrieval.dense_retriever.get_qdrant_client")
@patch("backend.rag.retrieval.dense_retriever.generate_embeddings")
def test_dense_search_returns_documents(
    mock_embeddings,
    mock_client,
):
    mock_embeddings.return_value = [[0.1, 0.2, 0.3]]

    point = MagicMock()
    point.payload = {
        "page_content": "Check Kubernetes readiness probes.",
        "source": "deployment_runbook.md",
        "document_id": "doc-123",
    }
    point.score = 0.92

    client = MagicMock()
    client.collection_exists.return_value = True
    client.query_points.return_value.points = [point]
    mock_client.return_value = client

    with patch(
        "backend.rag.retrieval.dense_retriever.get_settings"
    ) as mock_settings:
        mock_settings.return_value.qdrant_collection = "test_collection"
        mock_settings.return_value.retrieval_top_k = 10

        results = dense_search("Why is my API returning 503?")

    assert len(results) == 1
    assert "readiness probes" in results[0].page_content
    assert results[0].metadata["source"] == "deployment_runbook.md"
    assert results[0].metadata["retrieval_score"] == 0.92

    client.query_points.assert_called_once()


def test_dense_search_rejects_empty_query():
    with pytest.raises(ValueError):
        dense_search("   ")
