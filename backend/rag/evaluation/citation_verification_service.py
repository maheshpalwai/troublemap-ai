
import re


CITATION_PATTERN = re.compile(r"\[Source\s+(\d+)\]", re.IGNORECASE)


def extract_citation_ids(answer: str) -> list[int]:
    if not answer:
        return []

    return [
        int(match)
        for match in CITATION_PATTERN.findall(answer)
    ]


def verify_citations(answer: str, source_count: int) -> dict:
    citation_ids = extract_citation_ids(answer)

    unique_ids = sorted(set(citation_ids))

    valid_ids = [
        citation_id
        for citation_id in unique_ids
        if 1 <= citation_id <= source_count
    ]

    invalid_ids = [
        citation_id
        for citation_id in unique_ids
        if citation_id < 1 or citation_id > source_count
    ]

    return {
        "citation_present": bool(citation_ids),
        "total_citations": len(citation_ids),
        "unique_citations": len(unique_ids),
        "valid_citations": valid_ids,
        "invalid_citations": invalid_ids,
        "citation_validity": (
            round(len(valid_ids) / len(unique_ids), 4)
            if unique_ids else 0.0
        ),
        "all_citations_valid": (
            bool(unique_ids) and not invalid_ids
        ),
    }
