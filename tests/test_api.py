
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.models.rag_response import RAGResponse


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@patch("backend.api.routes.ask_troublemap")
def test_ask_endpoint(mock_ask):
    mock_ask.return_value = RAGResponse(
        question="Why is the API returning 503?",
        answer="Check Kubernetes readiness probes.",
        sources=[],
        retrieval_count=0,
        retrieval_time_ms=100.0,
        generation_time_ms=200.0,
        total_time_ms=300.0,
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the API returning 503?"
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == (
        "Check Kubernetes readiness probes."
    )


def test_ask_endpoint_rejects_short_question():
    response = client.post(
        "/api/v1/ask",
        json={"question": "Hi"},
    )

    assert response.status_code == 422


def test_ask_endpoint_rejects_missing_question():
    response = client.post(
        "/api/v1/ask",
        json={},
    )

    assert response.status_code == 422


@patch("backend.api.routes.ask_troublemap")
def test_ask_endpoint_handles_internal_error(mock_ask):
    mock_ask.side_effect = RuntimeError("Internal test error")

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Why is the API returning 503?"
        },
    )

    assert response.status_code == 500
    assert "Internal test error" not in response.text
