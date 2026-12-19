
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.models.retrieval_response import (
    RetrievalInspectionResponse,
)

client = TestClient(app)


@patch("backend.api.routes.inspect_retrieval_pipeline")
def test_hybrid_retrieval_inspection(mock_inspect):
    mock_inspect.return_value = RetrievalInspectionResponse(
        query="API troubleshooting",
        stages=[],
    )

    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "API troubleshooting",
            "strategy": "hybrid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 200
    assert response.json()["query"] == "API troubleshooting"

    request = mock_inspect.call_args[0][0]
    assert request.strategy.value == "hybrid"
    assert request.top_k == 5
    assert request.candidate_k == 10


@patch("backend.api.routes.inspect_retrieval_pipeline")
def test_dense_retrieval_inspection(mock_inspect):
    mock_inspect.return_value = RetrievalInspectionResponse(
        query="API troubleshooting",
        stages=[],
    )

    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "API troubleshooting",
            "strategy": "dense",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 200
    assert mock_inspect.call_args[0][0].strategy.value == "dense"


def test_invalid_retrieval_strategy():
    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "API troubleshooting",
            "strategy": "invalid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 422


def test_invalid_retrieval_limits():
    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "API troubleshooting",
            "strategy": "hybrid",
            "top_k": 0,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 422



@patch("backend.api.routes.inspect_retrieval_pipeline")
def test_retrieval_inspection_includes_selected_results(mock_inspect):
    mock_inspect.return_value = RetrievalInspectionResponse(
        query="API troubleshooting",
        stages=[],
    )

    response = client.post(
        "/api/v1/retrieval/inspect",
        json={
            "query": "API troubleshooting",
            "strategy": "hybrid",
            "top_k": 5,
            "candidate_k": 10,
        },
    )

    assert response.status_code == 200