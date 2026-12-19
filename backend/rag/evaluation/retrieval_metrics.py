
import math


def unique_document_codes(retrieved: list[str]) -> list[str]:
    return list(dict.fromkeys(
        code for code in retrieved if code
    ))


def hit_rate_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int,
) -> float:
    return float(bool(set(retrieved[:k]) & relevant))


def precision_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int,
) -> float:
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    return len(set(retrieved[:k]) & relevant) / k


def recall_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int,
) -> float:
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if not relevant:
        return 0.0

    return len(set(retrieved[:k]) & relevant) / len(relevant)


def mean_reciprocal_rank(
    retrieved: list[str],
    relevant: set[str],
) -> float:
    for rank, code in enumerate(retrieved, start=1):
        if code in relevant:
            return 1.0 / rank

    return 0.0


def ndcg_at_k(
    retrieved: list[str],
    relevant: set[str],
    k: int,
) -> float:
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    relevance_scores = [
        1 if code in relevant else 0
        for code in retrieved[:k]
    ]

    dcg = sum(
        score / math.log2(rank + 1)
        for rank, score in enumerate(relevance_scores, start=1)
    )

    ideal_count = min(len(relevant), k)

    ideal_dcg = sum(
        1 / math.log2(rank + 1)
        for rank in range(1, ideal_count + 1)
    )

    return dcg / ideal_dcg if ideal_dcg else 0.0
