
import json
from pathlib import Path

from retrieval import search_knowledge


BASE_DIR = Path(__file__).resolve().parent

EVAL_FILE = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
    / "retrieval_eval.json"
)


def load_evaluation_data():

    if not EVAL_FILE.exists():
        raise FileNotFoundError(
            f"Evaluation file not found: {EVAL_FILE}"
        )

    with EVAL_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Evaluation data must be a list.")

    return data


def evaluate_retrieval():

    test_cases = load_evaluation_data()

    top1_passed = 0
    hit_at_3_passed = 0

    print(f"Starting Retrieval Evaluation: {len(test_cases)} queries\n")

    for index, test_case in enumerate(test_cases, start=1):

        query_id = test_case["id"]
        question = test_case["question"]
        expected = test_case["expected_article"]

        results = search_knowledge(question, top_k=3)

        returned_ids = [
            result["article_id"]
            for result in results
        ]

        top1 = returned_ids[0] if returned_ids else None

        top1_pass = top1 == expected
        hit_at_3_pass = expected in returned_ids

        if top1_pass:
            top1_passed += 1

        if hit_at_3_pass:
            hit_at_3_passed += 1

        print(f"[{index}/{len(test_cases)}] {query_id}")
        print(f"  Question: {question}")
        print(f"  Expected: {expected}")
        print(f"  Returned: {returned_ids}")

        print(
            "  Top-1:",
            "PASS" if top1_pass else "FAIL"
        )

        print(
            "  Hit@3:",
            "PASS" if hit_at_3_pass else "FAIL"
        )

        print()

    total = len(test_cases)

    if total == 0:
        print("No evaluation queries found.")
        return

    print("========== RETRIEVAL EVALUATION ==========")

    print(f"Total queries: {total}")

    print(
        f"Top-1 Accuracy: "
        f"{top1_passed}/{total} "
        f"({top1_passed / total * 100:.2f}%)"
    )

    print(
        f"Hit@3: "
        f"{hit_at_3_passed}/{total} "
        f"({hit_at_3_passed / total * 100:.2f}%)"
    )

    print("===========================================")


if __name__ == "__main__":
    evaluate_retrieval()
