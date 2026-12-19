
import pytest

from backend.rag.evaluation.retrieval_metrics import (
    unique_document_codes,
    hit_rate_at_k,
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
    ndcg_at_k,
)


def test_unique_document_codes():
    retrieved = ["DB-001", "DB-001", "API-001", "AUTH-001"]

    assert unique_document_codes(retrieved) == [
        "DB-001",
        "API-001",
        "AUTH-001",
    ]


def test_hit_rate_at_k():
    retrieved = ["API-001", "DB-001", "AUTH-001"]
    relevant = {"DB-001"}

    assert hit_rate_at_k(retrieved, relevant, 2) == 1.0
    assert hit_rate_at_k(retrieved, relevant, 1) == 0.0


def test_precision_at_k():
    retrieved = ["API-001", "DB-001", "AUTH-001"]
    relevant = {"DB-001", "AUTH-001"}

    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(2 / 3)


def test_recall_at_k():
    retrieved = ["API-001", "DB-001"]
    relevant = {"DB-001", "AUTH-001"}

    assert recall_at_k(retrieved, relevant, 2) == 0.5


def test_mean_reciprocal_rank():
    retrieved = ["API-001", "DB-001", "AUTH-001"]
    relevant = {"DB-001", "AUTH-001"}

    assert mean_reciprocal_rank(retrieved, relevant) == 0.5


def test_ndcg_at_k():
    retrieved = ["API-001", "DB-001", "AUTH-001"]
    relevant = {"DB-001", "AUTH-001"}

    assert ndcg_at_k(retrieved, relevant, 3) == pytest.approx(
        0.6934264036
    )


def test_metrics_reject_invalid_k():
    with pytest.raises(ValueError):
        precision_at_k(["DB-001"], {"DB-001"}, 0)
