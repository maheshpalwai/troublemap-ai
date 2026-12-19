
from unittest.mock import patch

from fastapi.testclient import TestClient
from langchain_core.documents import Document

from backend.main import app
from backend.models.retrieval_response import (
    RetrievalInspectionResponse,
    RetrievalStage,
    RetrievedChunk,
)


client = TestClient(app)


def create_inspection_response():
    chunk = RetrievedChunk(
        rank=1,
        source="deployment_runbook.md",
        page_number=2,
        chunk_index=3,
        retrieval_score=0.85,
        rrf_score=0.032,
        reranking_score=1.75,
        excerpt="Check Kubernetes readiness probes.",
    )

    return RetrievalInspectionResponse(
        query="Why is the API returning 503?",
        stages=[
            RetrievalStage(
                stage_name="Dense Retrieval",
                total_results=1,
                results=[chunk],
            ),
            RetrievalStage(
                stage_name="BM25 Keyword Retrieval",
                total_results=1,
                results=[chunk],
            ),
            RetrievalStage(
                stage_name="Hybrid Retrieval (RRF)",
                total_results=1,
                results=[chunk],
            ),
            RetrievalStage(
                stage_name="Cross-Encoder Reranking",
                total_results=1,
                results=[chunk],
            ),
            RetrievalStage(
                stage_name="Selected Results",
                total_results=1,
                results=[chunk],
            ),
        ],
    )


@patch("backend.api.routes.inspect_retrieval_pipeline")
def test_inspect_retrieval_returns_all_stages(mock_inspect):
    mock_inspect.return_value = create_inspection_response()

    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "Why is the API returning 503?",
            "strategy": "hybrid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["stages"]) == 5

    assert data["stages"][0]["stage_name"] == "Dense Retrieval"
    assert data["stages"][1]["stage_name"] == "BM25 Keyword Retrieval"
    assert data["stages"][2]["stage_name"] == "Hybrid Retrieval (RRF)"
    assert data["stages"][3]["stage_name"] == "Cross-Encoder Reranking"
    assert data["stages"][4]["stage_name"] == "Selected Results"

    assert data["stages"][4]["results"][0]["source"] == (
        "deployment_runbook.md"
    )

    request = mock_inspect.call_args.args[0]

    assert request.query == "Why is the API returning 503?"
    assert request.strategy.value == "hybrid"


@patch("backend.api.routes.inspect_retrieval_pipeline")
def test_inspect_retrieval_handles_empty_results(mock_inspect):
    mock_inspect.return_value = RetrievalInspectionResponse(
        query="Why is the API returning 503?",
        stages=[
            RetrievalStage(
                stage_name=stage_name,
                total_results=0,
                results=[],
            )
            for stage_name in [
                "Dense Retrieval",
                "BM25 Keyword Retrieval",
                "Hybrid Retrieval (RRF)",
                "Cross-Encoder Reranking",
                "Selected Results",
            ]
        ],
    )

    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "Why is the API returning 503?",
            "strategy": "hybrid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 200

    stages = response.json()["stages"]

    assert len(stages) == 5

    for stage in stages:
        assert stage["total_results"] == 0
        assert stage["results"] == []


def test_inspect_retrieval_rejects_short_query():
    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "Hi",
            "strategy": "hybrid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 422
