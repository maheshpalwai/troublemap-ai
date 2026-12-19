
import ast
import json
import time
from pathlib import Path

from backend.rag.rag_pipeline import ask_troublemap
from backend.rag.evaluation.generation_evaluation_service import (
    evaluate_generation_answer,
    aggregate_generation_metrics,
)
from backend.rag.evaluation.semantic_fact_evaluation_service import (
    evaluate_semantic_fact_coverage,
)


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
    / "generation_evaluation_gemini_3_1_flash_lite_v4.json"
)


def save_checkpoint(results):
    summary = aggregate_generation_metrics(results)

    output = {
        "summary": summary,
        "results": results,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)


def generate_answer_with_retry(question):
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


def extract_answer_text(answer) -> str:
    if isinstance(answer, str):
        if answer.strip().startswith("[{"):
            try:
                answer = ast.literal_eval(answer)
            except (ValueError, SyntaxError):
                return answer
        else:
            return answer

    if isinstance(answer, list):
        text_parts = []

        for item in answer:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))

            elif getattr(item, "type", None) == "text":
                text_parts.append(getattr(item, "text", ""))

        return "\n".join(text_parts)

    return str(answer)


def run_generation_evaluation():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    results = []

    if OUTPUT_PATH.exists():
        with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
            existing = json.load(file)

        results = existing.get("results", [])

    completed_ids = {
        result["question_id"] for result in results
    }

    answerable_questions = [
        item for item in dataset
        if item["answerable"]
    ]

    for index, item in enumerate(answerable_questions, start=1):
        question_id = item["id"]

        if question_id in completed_ids:
            print(f"Skipping completed question: {question_id}")
            continue

        print(
            f"\nEvaluating {index}/{len(answerable_questions)}: "
            f"{question_id}"
        )

        response = generate_answer_with_retry(item["query"])

        answer = extract_answer_text(response.answer)
        source_count = len(response.sources)

        lexical_metrics = evaluate_generation_answer(
            answer=answer,
            expected_key_facts=item["expected_key_facts"],
            source_count=source_count,
        )

        print("Running semantic fact evaluation...")

        semantic_metrics = evaluate_semantic_fact_coverage(
            answer=answer,
            expected_key_facts=item["expected_key_facts"],
        )

        result = {
            "question_id": question_id,
            "question": item["query"],
            "answer": answer,
            **lexical_metrics,
            "semantic_fact_coverage": semantic_metrics["coverage"],
            "semantic_matched_facts": semantic_metrics["matched_facts"],
            "semantic_missing_facts": semantic_metrics["missing_facts"],
            "semantic_evaluation_status": semantic_metrics["evaluation_status"],
        }

        if "error" in semantic_metrics:
            result["semantic_evaluation_error"] = semantic_metrics["error"]

        results.append(result)

        save_checkpoint(results)
        completed_ids.add(question_id)

        print(
            f"Completed: {question_id} | "
            f"Lexical: {lexical_metrics['fact_coverage']} | "
            f"Semantic: {semantic_metrics['coverage']} | "
            f"Status: {semantic_metrics['evaluation_status']}"
        )

    summary = aggregate_generation_metrics(results)

    print("\nGeneration Evaluation Summary")
    print(json.dumps(summary, indent=2))

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_generation_evaluation()
