from backend.rag.evaluation.run_generation_evaluation import (
    extract_answer_text,
)


def test_extract_answer_from_string():
    assert extract_answer_text("Hello") == "Hello"


def test_extract_answer_from_content_blocks():
    answer = [
        {"type": "text", "text": "First paragraph"},
        {"type": "text", "text": "Second paragraph"},
    ]

    result = extract_answer_text(answer)

    assert result == "First paragraph\nSecond paragraph"


def test_extract_answer_from_empty_blocks():
    assert extract_answer_text([]) == ""



def test_extract_answer_from_stringified_content_blocks():
    answer = "[{'type': 'text', 'text': 'Hello from Gemini'}]"

    assert extract_answer_text(answer) == "Hello from Gemini"
