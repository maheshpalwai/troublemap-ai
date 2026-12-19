
from unittest.mock import patch

import pytest
from langchain_core.documents import Document

from backend.rag.rag_pipeline import ask_troublemap


@patch("backend.rag.rag_pipeline.generate_answer")
@patch("backend.rag.rag_pipeline.retrieve_documents")
def test_ask_troublemap_returns_complete_response(
    mock_retrieve,
    mock_generate,
):
    mock_retrieve.return_value = [
        Document(
            page_content="Check Kubernetes readiness probes.",
            metadata={
                "source": "deployment_runbook.md",
                "page_number": 3,
                "chunk_index": 2,
                "rrf_score": 0.03,
                "reranking_score": 0.91,
            },
        )
    ]

    mock_generate.return_value = (
        "Check the readiness probes and pod status."
    )

    response = ask_troublemap(
        "Why is our API returning 503?"
    )

    assert response.question == "Why is our API returning 503?"
    assert "readiness probes" in response.answer
    assert response.retrieval_count == 1

    assert response.sources[0].source == "deployment_runbook.md"
    assert response.sources[0].page_number == 3
    assert response.sources[0].reranking_score == 0.91

    assert response.total_time_ms >= 0
    assert response.retrieval_time_ms >= 0
    assert response.generation_time_ms >= 0


@patch("backend.rag.rag_pipeline.generate_answer")
@patch("backend.rag.rag_pipeline.retrieve_documents")
def test_ask_troublemap_handles_no_documents(
    mock_retrieve,
    mock_generate,
):
    mock_retrieve.return_value = []
    mock_generate.return_value = (
        "I could not find relevant information."
    )

    response = ask_troublemap("Unknown technical issue")

    assert response.retrieval_count == 0
    assert response.sources == []
    assert response.answer == (
        "I could not find relevant information."
    )


def test_ask_troublemap_rejects_empty_query():
    with pytest.raises(ValueError):
        ask_troublemap("   ")
