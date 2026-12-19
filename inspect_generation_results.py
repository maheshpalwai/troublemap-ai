
import json
from pathlib import Path

results_path = Path(
    "experiments/generation_evaluation_gemini_3_1_flash_lite.json"
)
dataset_path = Path("data/evaluation/evaluation_dataset.json")

with open(results_path, encoding="utf-8") as file:
    results_data = json.load(file)

with open(dataset_path, encoding="utf-8") as file:
    dataset = json.load(file)

print("RESULT STRUCTURE")
print("Top-level keys:", results_data.keys())
print("First result:")
print(json.dumps(results_data["results"][0], indent=2, ensure_ascii=False))

print("\nDATASET STRUCTURE")
print("Dataset type:", type(dataset).__name__)

if isinstance(dataset, dict):
    print("Dataset keys:", dataset.keys())
    questions = dataset.get("questions", [])
else:
    questions = dataset

print("First answerable question:")
for question in questions:
    if question.get("answerable") is True:
        print(json.dumps(question, indent=2, ensure_ascii=False))
        break
