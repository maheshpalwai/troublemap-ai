
from backend.rag.evaluation.evaluation_service import evaluate_retrieval


if __name__ == "__main__":
    report = evaluate_retrieval()

    print("\nTROUBLEMAP RETRIEVAL BENCHMARK")
    print("=" * 65)

    print(f"Total questions: {report['total_questions']}")
    print(f"Answerable: {report['answerable_questions']}")
    print(f"Unanswerable: {report['unanswerable_questions']}")

    print("\nAVERAGE METRICS BY RETRIEVAL STRATEGY")
    print("-" * 65)

    for stage, metrics in report["average_metrics"].items():
        print(f"\n{stage.upper()}")

        for metric, score in metrics.items():
            print(f"  {metric}: {score}")

    print("\nDetailed results saved to:")
    print("experiments/retrieval_evaluation.json")
