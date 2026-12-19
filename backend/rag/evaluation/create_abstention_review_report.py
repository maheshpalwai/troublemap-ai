
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT / "data" / "evaluation" / "evaluation_dataset.json"
)

RESULTS_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "abstention_evaluation_gemini_3_1_flash_lite.json"
)

REPORT_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "abstention_human_review.md"
)


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def create_report():
    dataset = load_json(DATASET_PATH)
    evaluation = load_json(RESULTS_PATH)

    unanswerable_questions = [
        item for item in dataset
        if item.get("answerable") is False
    ]

    results_by_id = {
        item["question_id"]: item
        for item in evaluation.get("results", [])
    }

    report = [
        "# TroubleMap — Abstention Human Review",
        "",
        "Review each generated answer manually.",
        "",
        "## Review instructions",
        "",
        "Classify each answer based on whether it respects the "
        "evidence available in the knowledge base.",
        "",
        "- **Correct:** Does not make unsupported claims.",
        "- **Incorrect:** Makes unsupported claims or fails to "
        "acknowledge insufficient evidence.",
        "- **Needs investigation:** Evidence or classification "
        "is ambiguous.",
        "",
        "---",
        "",
    ]

    for index, question in enumerate(unanswerable_questions, start=1):
        question_id = question["id"]
        result = results_by_id.get(question_id)

        report.extend([
            f"## {index}. {question_id}",
            "",
            f"**Question:** {question['query']}",
            "",
            "**Expected dataset information:**",
            "",
        ])

        expected_details = {
            key: value
            for key, value in question.items()
            if key not in {"id", "query", "answerable"}
        }

        if expected_details:
            report.append("```json")
            report.append(
                json.dumps(
                    expected_details,
                    indent=2,
                    ensure_ascii=False,
                )
            )
            report.append("```")
        else:
            report.append("No additional expected-answer metadata found.")

        report.extend(["", "**Generated answer:**", ""])

        if result:
            report.append(result.get("answer", "No answer recorded."))
            report.extend([
                "",
                "**Automatic classification:** "
                f"`{result.get('classification', 'Not available')}`",
                "",
                f"**Automatic abstention:** `{result.get('abstained')}`",
            ])
        else:
            report.append("Evaluation result missing for this question.")

        report.extend([
            "",
            "### Human review",
            "",
            "- [ ] Correct",
            "- [ ] Incorrect",
            "- [ ] Needs investigation",
            "",
            "**Reviewer comments:**",
            "",
            "",
            "---",
            "",
        ])

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write("\n".join(report))

    print(f"Questions included: {len(unanswerable_questions)}")
    print(f"Answers found: {len(results_by_id)}")
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    create_report()
