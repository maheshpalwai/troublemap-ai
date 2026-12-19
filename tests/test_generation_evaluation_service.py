from backend.rag.evaluation.generation_evaluation_service import (
    evaluate_generation_answer,
    aggregate_generation_metrics,
)


def test_evaluate_generation_answer():
    result = evaluate_generation_answer(
        answer="Nexora uses PostgreSQL 16. Check [Source 1].",
        expected_key_facts=[
            "PostgreSQL 16",
            "Redis 7",
        ],
    )

    assert result == {
        "fact_coverage": 0.5,
        "citation_present": True,
    }


def test_aggregate_generation_metrics():
    results = [
        {
            "fact_coverage": 1.0,
            "citation_present": True,
        },
        {
            "fact_coverage": 0.5,
            "citation_present": True,
        },
        {
            "fact_coverage": 0.5,
            "citation_present": False,
        },
    ]

    result = aggregate_generation_metrics(results)

    assert result == {
        "total_questions": 3,
        "average_fact_coverage": 0.6667,
        "citation_rate": 0.6667,
        "citation_checked_answers": 0,
        "citation_validity_rate": 0.0,
        "invalid_citation_answers": 0,
    }


def test_aggregate_empty_results():
    result = aggregate_generation_metrics([])

    assert result == {
        "total_questions": 0,
        "average_fact_coverage": 0.0,
        "citation_rate": 0.0,
        "citation_checked_answers": 0,
        "citation_validity_rate": 0.0,
        "invalid_citation_answers": 0,
    }




def test_evaluate_generation_answer_with_citation_verification():
    from backend.rag.evaluation.generation_evaluation_service import (
        evaluate_generation_answer,
    )

    result = evaluate_generation_answer(
        answer="Check [Source 1] and [Source 3].",
        expected_key_facts=[],
        source_count=2,
    )

    assert result["citation_present"] is True
    assert result["citation_validity"] == 0.5
    assert result["all_citations_valid"] is False
    assert result["invalid_citations"] == [3]


def test_aggregate_generation_metrics_with_citation_validity():
    from backend.rag.evaluation.generation_evaluation_service import (
        aggregate_generation_metrics,
    )

    results = [
        {
            "fact_coverage": 0.8,
            "citation_present": True,
            "all_citations_valid": True,
        },
        {
            "fact_coverage": 0.6,
            "citation_present": True,
            "all_citations_valid": False,
        },
        {
            "fact_coverage": 0.4,
            "citation_present": False,
            "all_citations_valid": False,
        },
    ]

    summary = aggregate_generation_metrics(results)

    assert summary["citation_checked_answers"] == 2
    assert summary["citation_validity_rate"] == 0.5
    assert summary["invalid_citation_answers"] == 1
