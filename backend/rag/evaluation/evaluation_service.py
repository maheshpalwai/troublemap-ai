
import json
from pathlib import Path

from backend.core.config import get_settings
from backend.rag.retrieval.retrieval_service import run_retrieval
from backend.rag.evaluation.retrieval_metrics import (
    unique_document_codes,
    hit_rate_at_k,
    precision_at_k,
    recall_at_k,
    mean_reciprocal_rank,
    ndcg_at_k,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_PATH = PROJECT_ROOT / "data" / "evaluation" / "evaluation_dataset.json"
RESULTS_PATH = PROJECT_ROOT / "experiments" / "retrieval_evaluation.json"

STAGES = ["dense", "bm25", "hybrid", "reranked"]


def load_evaluation_dataset() -> list[dict]:
    with DATASET_PATH.open(encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("Evaluation dataset must be a JSON list.")

    return dataset


def calculate_metrics(
    retrieved: list[str],
    relevant: set[str],
    k: int,
) -> dict:
    return {
        f"hit_rate@{k}": hit_rate_at_k(retrieved, relevant, k),
        f"precision@{k}": precision_at_k(retrieved, relevant, k),
        f"recall@{k}": recall_at_k(retrieved, relevant, k),
        "mrr": mean_reciprocal_rank(retrieved, relevant),
        f"ndcg@{k}": ndcg_at_k(retrieved, relevant, k),
    }


def evaluate_retrieval() -> dict:
    dataset = load_evaluation_dataset()
    settings = get_settings()
    k = settings.reranking_top_k

    answerable_questions = [
        item for item in dataset
        if item.get("answerable") is True
    ]

    unanswerable_count = sum(
        item.get("answerable") is False
        for item in dataset
    )

    stage_results = {stage: [] for stage in STAGES}

    for item in answerable_questions:
        stages = run_retrieval(item["query"])
        relevant = set(item["relevant_document_ids"])

        for stage in STAGES:
            documents = stages[stage]

            raw_codes = [
                document.metadata.get("document_code")
                for document in documents
            ]

            if any(not code for code in raw_codes):
                raise ValueError(
                    f"Missing document_code in {stage} results "
                    f"for question {item['id']}."
                )

            retrieved_codes = unique_document_codes(raw_codes)

            stage_results[stage].append({
                "question_id": item["id"],
                "retrieved_documents": retrieved_codes,
                "relevant_documents": sorted(relevant),
                "metrics": calculate_metrics(
                    retrieved_codes,
                    relevant,
                    k,
                ),
            })

    if not answerable_questions:
        raise ValueError("No answerable evaluation questions found.")

    average_metrics = {}

    for stage, results in stage_results.items():
        metric_names = results[0]["metrics"].keys()

        average_metrics[stage] = {
            metric: round(
                sum(result["metrics"][metric] for result in results)
                / len(results),
                4,
            )
            for metric in metric_names
        }

    report = {
        "total_questions": len(dataset),
        "answerable_questions": len(answerable_questions),
        "unanswerable_questions": unanswerable_count,
        "evaluation_k": k,
        "evaluated_questions": len(answerable_questions),
        "average_metrics": average_metrics,
        "stage_results": stage_results,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report
