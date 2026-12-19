
import json
import time
from pathlib import Path

from backend.rag.evaluation.abstention_evaluation_service import (
    evaluate_abstention_answer,
    aggregate_abstention_metrics,
)
from backend.rag.rag_pipeline import ask_troublemap


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "evaluation"
    / "evaluation_dataset.json"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "abstention_evaluation_gemini_3_1_flash_lite.json"
)


def extract_answer_text(answer) -> str:
    if isinstance(answer, str):
        return answer

    if isinstance(answer, list):
        text_parts = []

        for item in answer:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))

        return "\n".join(text_parts)

    return str(answer)


def load_dataset() -> list[dict]:
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    return [
        item for item in dataset
        if item.get("answerable") is False
    ]


def load_checkpoint() -> list[dict]:
    if not OUTPUT_PATH.exists():
        return []

    with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("results", [])


def save_checkpoint(results: list[dict]) -> None:
    summary = aggregate_abstention_metrics(results)

    output = {
        "summary": summary,
        "results": results,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)


def generate_answer_with_retry(question: str):
    for attempt in range(1, 4):
        try:
            return ask_troublemap(question)

        except Exception as error:
            error_message = str(error)

            if "RESOURCE_EXHAUSTED" in error_message or "429" in error_message:
                raise RuntimeError(
                    "Gemini quota exceeded. "
                    "Resume evaluation after quota becomes available."
                ) from error

            print(f"Attempt {attempt}/3 failed: {error}")

            if attempt == 3:
                raise

            time.sleep(2 ** attempt)


def run_evaluation():
    questions = load_dataset()
    results = load_checkpoint()

    completed_ids = {
        result["question_id"] for result in results
    }

    print(f"Unanswerable questions: {len(questions)}")
    print(f"Previously completed: {len(completed_ids)}")

    for index, item in enumerate(questions, start=1):
        question_id = item["id"]

        if question_id in completed_ids:
            continue

        print(
            f"Evaluating {index}/{len(questions)}: {question_id}"
        )

        response = generate_answer_with_retry(item["query"])

        answer = extract_answer_text(response.answer)

        evaluation = evaluate_abstention_answer(answer)

        result = {
            "question_id": question_id,
            "question": item["query"],
            "answer": answer,
            **evaluation,
        }

        results.append(result)
        save_checkpoint(results)

        print(f"Completed: {question_id}")

    summary = aggregate_abstention_metrics(results)

    print("\nAbstention Evaluation Summary")
    print(json.dumps(summary, indent=2))

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_evaluation()
