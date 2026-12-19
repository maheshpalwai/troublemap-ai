
from unittest.mock import MagicMock, patch

import pytest
from langchain_core.documents import Document

from backend.rag.generation.llm_service import (
    build_prompt,
    generate_answer,
)


def test_build_prompt_includes_question_and_evidence():
    documents = [
        Document(
            page_content="Check Kubernetes readiness probes.",
            metadata={
                "source": "deployment.md",
                "page_number": 3,
                "chunk_index": 2,
            },
        )
    ]

    prompt = build_prompt(
        "Why is the API returning 503?",
        documents,
    )

    assert "Why is the API returning 503?" in prompt
    assert "Check Kubernetes readiness probes." in prompt
    assert "deployment.md" in prompt
    assert "[Source 1]" in prompt


def test_generate_answer_returns_llm_response():
    mock_llm = MagicMock()
    mock_llm.invoke.return_value.content = "Check readiness probes."

    documents = [
        Document(page_content="Kubernetes readiness probes.")
    ]

    with patch(
        "backend.rag.generation.llm_service.get_llm",
        return_value=mock_llm,
    ):
        answer = generate_answer(
            "Why is the API returning 503?",
            documents,
        )

    assert answer == "Check readiness probes."
    mock_llm.invoke.assert_called_once()


def test_generate_answer_handles_empty_documents():
    answer = generate_answer(
        "Why is the API returning 503?",
        [],
    )

    assert "could not find relevant information" in answer


def test_generate_answer_rejects_empty_question():
    with pytest.raises(ValueError):
        generate_answer(" ", [])
