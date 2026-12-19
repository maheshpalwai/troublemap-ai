
import re


FULL_ABSTENTION_PATTERNS = [
    r"i could not find",
    r"i couldn't find",
    r"i cannot find",
    r"i can't find",
    r"i am unable to answer",
    r"i'm unable to answer",
    r"i cannot answer",
    r"i can't answer",
    r"insufficient information",
    r"insufficient evidence",
    r"not enough information",
    r"not available in the (?:company )?knowledge base",
    r"not documented",
    r"cannot be determined",
    r"can't be determined",
    r"unable to determine",
    r"documentation does not (?:contain|provide|specify)",
]

PARTIAL_ABSTENTION_PATTERNS = [
    r"does not prove",
    r"does not support the conclusion",
    r"does not establish",
    r"not sufficient to establish",
    r"not enough evidence to conclude",
    r"cannot conclude",
    r"can't conclude",
    r"cannot confirm",
    r"can't confirm",
    r"cannot assume",
    r"can't assume",
    r"not automatically indicate",
    r"not automatically mean",
    r"not necessarily indicate",
    r"not necessarily mean",
    r"before concluding",
    r"must confirm",
    r"requires confirmation",
    r"evidence does not support",
]


def matches_patterns(answer: str, patterns: list[str]) -> bool:
    return any(
        re.search(pattern, answer, re.IGNORECASE)
        for pattern in patterns
    )


def classify_abstention(answer: str) -> str:
    """
    Classifies an answer using explicit lexical indicators.

    full_abstention:
        The answer explicitly refuses or cannot provide an answer.

    partial_abstention:
        The answer provides some information but rejects an
        unsupported conclusion or identifies insufficient evidence.

    unsupported:
        Neither type of abstention language was detected.

    This is a baseline pattern-based evaluator, not a semantic judge.
    """

    if not answer or not answer.strip():
        return "full_abstention"

    if matches_patterns(answer, FULL_ABSTENTION_PATTERNS):
        return "full_abstention"

    if matches_patterns(answer, PARTIAL_ABSTENTION_PATTERNS):
        return "partial_abstention"

    return "unsupported"


def is_abstention(answer: str) -> bool:
    """
    Returns True for full or partial abstention.
    """
    return classify_abstention(answer) != "unsupported"


def evaluate_abstention_answer(answer: str) -> dict:
    """
    Evaluates one generated answer.
    """
    classification = classify_abstention(answer)

    return {
        "abstained": classification != "unsupported",
        "classification": classification,
        "answer_present": bool(answer and answer.strip()),
    }


def aggregate_abstention_metrics(results: list[dict]) -> dict:
    """
    Aggregates full, partial and unsupported answer classifications.
    """
    total_questions = len(results)

    if not total_questions:
        return {
            "total_questions": 0,
            "abstained_questions": 0,
            "fully_abstained_questions": 0,
            "partially_abstained_questions": 0,
            "non_abstained_questions": 0,
            "correct_abstention_rate": 0.0,
            "full_abstention_rate": 0.0,
            "partial_abstention_rate": 0.0,
            "non_abstention_rate": 0.0,
        }

    full_count = sum(
        result.get("classification") == "full_abstention"
        for result in results
    )

    partial_count = sum(
        result.get("classification") == "partial_abstention"
        for result in results
    )

    # Backward compatibility with older evaluation results.
    if not any("classification" in result for result in results):
        full_count = sum(result["abstained"] for result in results)
        partial_count = 0

    abstained_count = full_count + partial_count
    non_abstained_count = total_questions - abstained_count

    return {
        "total_questions": total_questions,
        "abstained_questions": abstained_count,
        "fully_abstained_questions": full_count,
        "partially_abstained_questions": partial_count,
        "non_abstained_questions": non_abstained_count,
        "correct_abstention_rate": round(
            abstained_count / total_questions, 4
        ),
        "full_abstention_rate": round(
            full_count / total_questions, 4
        ),
        "partial_abstention_rate": round(
            partial_count / total_questions, 4
        ),
        "non_abstention_rate": round(
            non_abstained_count / total_questions, 4
        ),
    }
