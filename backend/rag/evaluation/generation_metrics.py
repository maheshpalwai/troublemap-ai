
import re


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def expected_fact_coverage_details(
    answer: str,
    expected_key_facts: list[str],
) -> dict:
    """
    Calculates expected fact coverage and identifies matched/missing facts.

    Supports exact phrase matching and limited wording variations.
    """
    matched_facts = []
    missing_facts = []

    if not expected_key_facts:
        return {
            "coverage": 0.0,
            "fact_coverage": 0.0,
            "matched_facts": matched_facts,
            "missing_facts": missing_facts,
        }

    normalized_answer = normalize_text(answer)
    answer_tokens = set(normalized_answer.split())

    # Limited substitutions for known wording variations.
    substitutions = {
        "api": "",
        "configured": "",
        "maximum": "",
    }

    for fact in expected_key_facts:
        normalized_fact = normalize_text(fact)

        if not normalized_fact:
            missing_facts.append(fact)
            continue

        if normalized_fact in normalized_answer:
            matched_facts.append(fact)
            continue

        fact_tokens = set(normalized_fact.split())

        for word, replacement in substitutions.items():
            fact_tokens.discard(word)
            if replacement:
                fact_tokens.add(replacement)

        if fact_tokens and fact_tokens.issubset(answer_tokens):
            matched_facts.append(fact)
        else:
            missing_facts.append(fact)

    coverage = round(
        len(matched_facts) / len(expected_key_facts),
        4,
    )

    return {
        "coverage": coverage,
        "fact_coverage": coverage,
        "matched_facts": matched_facts,
        "missing_facts": missing_facts,
    }


def expected_fact_coverage(
    answer: str,
    expected_key_facts: list[str],
) -> float:
    details = expected_fact_coverage_details(
        answer,
        expected_key_facts,
    )
    return details["coverage"]


def has_citations(answer: str) -> bool:
    pattern = r"\[Source\s+\d+\]"
    return bool(re.search(pattern, answer, re.IGNORECASE))
