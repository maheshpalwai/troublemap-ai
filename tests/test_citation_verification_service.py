
from backend.rag.evaluation.citation_verification_service import (
    extract_citation_ids,
    verify_citations,
)


def test_extract_citation_ids():
    answer = "Check [Source 1] and [Source 2]."
    assert extract_citation_ids(answer) == [1, 2]


def test_extract_duplicate_citations():
    answer = "[Source 1] supports this. See [Source 1] again."
    assert extract_citation_ids(answer) == [1, 1]


def test_valid_citations():
    result = verify_citations(
        "Check [Source 1] and [Source 2].",
        source_count=2,
    )

    assert result["all_citations_valid"] is True
    assert result["citation_validity"] == 1.0


def test_invalid_citation():
    result = verify_citations(
        "Check [Source 1] and [Source 5].",
        source_count=2,
    )

    assert result["valid_citations"] == [1]
    assert result["invalid_citations"] == [5]
    assert result["all_citations_valid"] is False


def test_no_citations():
    result = verify_citations(
        "The service experienced an outage.",
        source_count=3,
    )

    assert result["citation_present"] is False
    assert result["citation_validity"] == 0.0


def test_empty_answer():
    assert extract_citation_ids("") == []


def test_zero_sources():
    result = verify_citations(
        "Check [Source 1].",
        source_count=0,
    )

    assert result["all_citations_valid"] is False
    assert result["invalid_citations"] == [1]
