
import json

from types import SimpleNamespace

from backend.rag.evaluation.semantic_fact_evaluation_service import (
    evaluate_semantic_fact_coverage,
)


class FakeLLM:
    def __init__(self, response):
        self.response = response

    def invoke(self, prompt):
        return SimpleNamespace(content=self.response)


def test_semantic_coverage_accepts_equivalent_wording(monkeypatch):
    response = json.dumps({
        "results": [
            {"fact_index": 0, "supported": True},
            {"fact_index": 1, "supported": True},
        ]
    })

    monkeypatch.setattr(
        "backend.rag.evaluation.semantic_fact_evaluation_service.get_llm",
        lambda: FakeLLM(response),
    )

    result = evaluate_semantic_fact_coverage(
        "A missing Redis key is retrieved from PostgreSQL.",
        [
            "Missing key",
            "Database fallback",
        ],
    )

    assert result["coverage"] == 1.0
    assert len(result["matched_facts"]) == 2
    assert result["missing_facts"] == []


def test_semantic_coverage_detects_missing_facts(monkeypatch):
    response = json.dumps({
        "results": [
            {"fact_index": 0, "supported": True},
            {"fact_index": 1, "supported": False},
        ]
    })

    monkeypatch.setattr(
        "backend.rag.evaluation.semantic_fact_evaluation_service.get_llm",
        lambda: FakeLLM(response),
    )

    result = evaluate_semantic_fact_coverage(
        "The application uses PostgreSQL 16.",
        [
            "PostgreSQL 16",
            "Redis cache expiration",
        ],
    )

    assert result["coverage"] == 0.5
    assert result["matched_facts"] == ["PostgreSQL 16"]
    assert result["missing_facts"] == ["Redis cache expiration"]


def test_semantic_coverage_without_expected_facts():
    result = evaluate_semantic_fact_coverage(
        "Some answer",
        [],
    )

    assert result["coverage"] == 0.0
    assert result["evaluation_status"] == "completed"


def test_semantic_coverage_handles_empty_answer():
    result = evaluate_semantic_fact_coverage(
        "",
        ["PostgreSQL 16"],
    )

    assert result["coverage"] == 0.0
    assert result["missing_facts"] == ["PostgreSQL 16"]


def test_semantic_coverage_handles_invalid_llm_response(monkeypatch):
    monkeypatch.setattr(
        "backend.rag.evaluation.semantic_fact_evaluation_service.get_llm",
        lambda: FakeLLM("Invalid response"),
    )

    result = evaluate_semantic_fact_coverage(
        "The application uses PostgreSQL.",
        ["PostgreSQL"],
    )

    assert result["coverage"] is None
    assert result["evaluation_status"] == "failed"
