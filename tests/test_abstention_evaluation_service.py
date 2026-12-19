
from backend.rag.evaluation.abstention_evaluation_service import (
    classify_abstention,
    is_abstention,
    evaluate_abstention_answer,
    aggregate_abstention_metrics,
)


def test_detects_full_abstention():
    answer = "I could not find sufficient information in the knowledge base."
    assert classify_abstention(answer) == "full_abstention"


def test_detects_partial_abstention():
    answer = (
        "The pod restart does not prove an OOM condition. "
        "You must confirm the OOMKilled event before concluding."
    )
    assert classify_abstention(answer) == "partial_abstention"


def test_detects_unsupported_answer():
    answer = "The pod was terminated because of memory pressure."
    assert classify_abstention(answer) == "unsupported"


def test_empty_answer_is_full_abstention():
    assert classify_abstention("") == "full_abstention"


def test_is_abstention():
    assert is_abstention("Insufficient evidence to answer.")
    assert is_abstention("This does not prove an OOM condition.")
    assert not is_abstention("The pod was terminated due to OOM.")


def test_evaluate_abstention_answer():
    result = evaluate_abstention_answer(
        "The evidence does not support this conclusion."
    )

    assert result == {
        "abstained": True,
        "classification": "partial_abstention",
        "answer_present": True,
    }


def test_aggregate_abstention_metrics():
    results = [
        {"classification": "full_abstention"},
        {"classification": "partial_abstention"},
        {"classification": "unsupported"},
    ]

    summary = aggregate_abstention_metrics(results)

    assert summary["total_questions"] == 3
    assert summary["abstained_questions"] == 2
    assert summary["fully_abstained_questions"] == 1
    assert summary["partially_abstained_questions"] == 1
    assert summary["non_abstained_questions"] == 1
    assert summary["correct_abstention_rate"] == 0.6667


def test_empty_aggregation():
    summary = aggregate_abstention_metrics([])

    assert summary["total_questions"] == 0
    assert summary["correct_abstention_rate"] == 0.0
