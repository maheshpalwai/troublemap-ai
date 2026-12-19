
import json

from pathlib import Path

path = Path("experiments/retrieval_evaluation.json")

with path.open(encoding="utf-8") as file:
    report = json.load(file)

hybrid_results = report["stage_results"]["hybrid"]
reranked_results = report["stage_results"]["reranked"]

reranked_by_id = {
    item["question_id"]: item
    for item in reranked_results
}

degraded = []

for hybrid in hybrid_results:
    reranked = reranked_by_id[hybrid["question_id"]]

    hybrid_ndcg = hybrid["metrics"]["ndcg@5"]
    reranked_ndcg = reranked["metrics"]["ndcg@5"]

    if reranked_ndcg < hybrid_ndcg:
        degraded.append({
            "question_id": hybrid["question_id"],
            "hybrid_ndcg": hybrid_ndcg,
            "reranked_ndcg": reranked_ndcg,
            "hybrid_documents": hybrid["retrieved_documents"],
            "reranked_documents": reranked["retrieved_documents"],
        })

degraded.sort(
    key=lambda item: item["hybrid_ndcg"] - item["reranked_ndcg"],
    reverse=True,
)

print("\nQUESTIONS WHERE RERANKING REDUCED NDCG")
print("=" * 65)

for item in degraded:
    print(f"\nQuestion: {item['question_id']}")
    print(f"Hybrid NDCG:   {item['hybrid_ndcg']:.4f}")
    print(f"Reranked NDCG: {item['reranked_ndcg']:.4f}")
    print(f"Hybrid docs:   {item['hybrid_documents']}")
    print(f"Reranked docs: {item['reranked_documents']}")

print("\nSUMMARY")
print(f"Total evaluated: {len(hybrid_results)}")
print(f"Reranking degraded: {len(degraded)}")
print(f"Reranking improved: {sum(
    reranked_by_id[item['question_id']]['metrics']['ndcg@5']
    > item['metrics']['ndcg@5']
    for item in hybrid_results
)}")
print(f"Unchanged: {len(hybrid_results) - len(degraded) - sum(
    reranked_by_id[item['question_id']]['metrics']['ndcg@5']
    > item['metrics']['ndcg@5']
    for item in hybrid_results
)}")
