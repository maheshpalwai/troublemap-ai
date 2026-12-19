import json
from pathlib import Path

dataset_path = Path("data/evaluation/evaluation_dataset.json")
results_path = Path("experiments/generation_evaluation.json")

with open(dataset_path, encoding="utf-8") as f:
    dataset = json.load(f)

with open(results_path, encoding="utf-8") as f:
    evaluation = json.load(f)

answerable = [item for item in dataset if item["answerable"]]
results = evaluation["results"]

print("Dataset answerable questions:", len(answerable))
print("Evaluated questions:", len(results))
print("Unique evaluated IDs:", len({
    item["question_id"] for item in results
}))

print("\nEvaluated question IDs:")

for item in results:
    print(item["question_id"])

print("\nFirst three evaluation results:")

for item in results[:3]:
    print("\nQuestion:", item["question"])
    print("Answer:", item["answer"][:800])
    print("Fact coverage:", item["fact_coverage"])
    print("Citation present:", item["citation_present"])