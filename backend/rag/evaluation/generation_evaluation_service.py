
from backend.rag.evaluation.generation_metrics import (
    expected_fact_coverage_details,
    has_citations,
)

from backend.rag.evaluation.citation_verification_service import (
    verify_citations,
)


def evaluate_generation_answer(
    answer: str,
    expected_key_facts: list[str],
    source_count: int | None = None,
) -> dict:
    details = expected_fact_coverage_details(
        answer,
        expected_key_facts,
    )

    metrics = {
        "fact_coverage": details["coverage"],
        "citation_present": has_citations(answer),
    }

    if source_count is not None:
        citation_metrics = verify_citations(
            answer,
            source_count,
        )

        metrics.update({
            "citation_validity": citation_metrics["citation_validity"],
            "all_citations_valid": citation_metrics["all_citations_valid"],
            "invalid_citations": citation_metrics["invalid_citations"],
            "source_count": source_count,
        })

    return metrics


def aggregate_generation_metrics(results: list[dict]) -> dict:
    if not results:
        return {
            "total_questions": 0,
            "average_fact_coverage": 0.0,
            "citation_rate": 0.0,
            "citation_checked_answers": 0,
            "citation_validity_rate": 0.0,
            "invalid_citation_answers": 0,
            "semantic_evaluated_answers": 0,
            "average_semantic_fact_coverage": 0.0,
            "semantic_evaluation_failures": 0,
        }

    total_questions = len(results)

    average_fact_coverage = sum(
        result["fact_coverage"] for result in results
    ) / total_questions

    citation_count = sum(
        result["citation_present"] for result in results
    )

    checked_results = [
        result for result in results
        if result.get("citation_present")
        and "all_citations_valid" in result
    ]

    valid_answers = sum(
        result["all_citations_valid"]
        for result in checked_results
    )

    invalid_answers = len(checked_results) - valid_answers

    semantic_results = [
        result for result in results
        if result.get("semantic_evaluation_status") == "completed"
        and isinstance(result.get("semantic_fact_coverage"), (int, float))
    ]

    semantic_failures = sum(
        result.get("semantic_evaluation_status") == "failed"
        for result in results
    )

    average_semantic_coverage = (
        sum(
            result["semantic_fact_coverage"]
            for result in semantic_results
        ) / len(semantic_results)
        if semantic_results else 0.0
    )

    return {
        "total_questions": total_questions,
        "average_fact_coverage": round(
            average_fact_coverage, 4
        ),
        "citation_rate": round(
            citation_count / total_questions, 4
        ),
        "citation_checked_answers": len(checked_results),
        "citation_validity_rate": round(
            valid_answers / len(checked_results), 4
        ) if checked_results else 0.0,
        "invalid_citation_answers": invalid_answers,
        "semantic_evaluated_answers": len(semantic_results),
        "average_semantic_fact_coverage": round(
            average_semantic_coverage, 4
        ),
        "semantic_evaluation_failures": semantic_failures,
    }
