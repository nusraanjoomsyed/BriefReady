import json
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Folder containing saved AI results
RESULTS_DIR = BASE_DIR / "evaluation_results"

# Expected findings are imported from our evaluation script
from tests.evaluate_accuracy import EXPECTED_FINDINGS

print("BriefReady Accuracy Scoring")
print("Results folder:", RESULTS_DIR)
def load_results():

    result_files = list(
        RESULTS_DIR.glob("accuracy_results_*.json")
    )

    if not result_files:
        raise FileNotFoundError(
            "No saved evaluation results found."
        )

    latest_file = max(
        result_files,
        key=lambda file: file.stat().st_mtime
    )

    with open(latest_file, "r", encoding="utf-8") as file:
        results = json.load(file)

    print("\nLoaded results from:")
    print(latest_file)

    print("\nAvailable test cases:")
    print(sorted(results.keys()))

    return results

def validate_results(results):

    successful = 0
    failed = 0

    for case_id, result in results.items():

        if isinstance(result, dict) and "error" not in result:
            successful += 1
        else:
            failed += 1

    print("\nRESULT SUMMARY")
    print("Successful cases:", successful)
    print("Failed cases:", failed)
    print("Total cases:", len(results))


if __name__ == "__main__":

    saved_results = load_results()

    validate_results(saved_results)

CATEGORY_SCORES = {
    "requirements": {
        "TP": 0,
        "FP": 0,
        "FN": 0
    },
    "ambiguities": {
        "TP": 0,
        "FP": 0,
        "FN": 0
    },
    "contradictions": {
        "TP": 0,
        "FP": 0,
        "FN": 0
    },
    "dependencies": {
        "TP": 0,
        "FP": 0,
        "FN": 0
    },
    "clarification_questions": {
        "TP": 0,
        "FP": 0,
        "FN": 0
    }
}

def calculate_metrics(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if (tp + fp) > 0 else 0
    )

    recall = (
        tp / (tp + fn)
        if (tp + fn) > 0 else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0 else 0
    )

    return {
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1_score * 100, 2)
    }
MANUAL_REVIEW = {
    1: {
        "requirements": {"TP": 12, "FP": 0, "FN": 0},
        "ambiguities": {"TP": 2, "FP": 0, "FN": 0},
        "contradictions": {"TP": 0, "FP": 0, "FN": 0},
        "dependencies": {"TP": 3, "FP": 1, "FN": 0},
        "clarification_questions": {"TP": 3, "FP": 0, "FN": 0}
    }
}