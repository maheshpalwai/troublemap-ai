from backend.rag.evaluation.generation_metrics import (
    normalize_text,
    expected_fact_coverage,
    has_citations,
)


def test_normalize_text():
    result = normalize_text("PostgreSQL 16, API Server!")

    assert result == "postgresql 16 api server"


def test_expected_fact_coverage():
    answer = (
        "Nexora Cloud uses PostgreSQL 16. "
        "The API connection pool allows 20 connections per API instance."
    )

    expected_facts = [
        "PostgreSQL 16",
        "20 connections per API instance",
        "5 second timeout",
    ]

    result = expected_fact_coverage(answer, expected_facts)

    assert result == 0.6667


def test_expected_fact_coverage_with_all_facts():
    answer = "The system uses PostgreSQL 16."

    result = expected_fact_coverage(
        answer,
        ["PostgreSQL 16"],
    )

    assert result == 1.0


def test_expected_fact_coverage_without_facts():
    result = expected_fact_coverage("Some answer", [])

    assert result == 0.0


def test_has_citations():
    answer = "Check the deployment runbook [Source 1]."

    assert has_citations(answer)


def test_has_no_citations():
    answer = "Check the deployment runbook."

    assert not has_citations(answer)



def test_fact_coverage_allows_wording_variation():
    answer = "The maximum pool size is 20 connections per instance."
    facts = ["20 connections per API instance"]

    assert expected_fact_coverage(answer, facts) == 1.0


def test_fact_coverage_detects_missing_facts():
    answer = "Nexora Cloud uses PostgreSQL 16."
    facts = ["PostgreSQL 16", "20 connections per API instance"]

    assert expected_fact_coverage(answer, facts) == 0.5
