
from datasets import load_tickets
from triage import triage_ticket


def evaluate_tickets():
    tickets = load_tickets()

    fields_to_check = [
        "language",
        "category",
        "subcategory",
        "impact",
        "urgency",
        "priority",
        "contains_pii",
    ]

    total_passed = {field: 0 for field in fields_to_check}
    total_failed = {field: 0 for field in fields_to_check}

    successful_tickets = 0
    error_tickets = 0

    print(f"Starting evaluation for {len(tickets)} tickets...\n")

    for index, ticket in enumerate(tickets, start=1):
        print(f"[{index}/{len(tickets)}] Testing {ticket['ticket_id']}")

        try:
            result = triage_ticket(ticket)

        except Exception as error:
            error_tickets += 1
            print(f"  REQUEST ERROR: {error}")
            continue

        successful_tickets += 1
        expected = ticket["answer_key"]

        for field in fields_to_check:
            actual = getattr(result, field)

            if hasattr(actual, "value"):
                actual = actual.value

            expected_value = expected[field]

            if actual == expected_value:
                total_passed[field] += 1
            else:
                total_failed[field] += 1
                print(
                    f"  FAIL: {field} | "
                    f"Expected: {expected_value} | "
                    f"Got: {actual}"
                )

    print("\n========== EVALUATION REPORT ==========")

    print(f"Total tickets: {len(tickets)}")
    print(f"Successfully evaluated: {successful_tickets}")
    print(f"Request errors: {error_tickets}")

    if successful_tickets == 0:
        print("\nNo successful evaluations to calculate accuracy.")
        return

    print("\n---------- FIELD ACCURACY ----------")

    overall_passed = sum(total_passed.values())
    overall_failed = sum(total_failed.values())
    total_comparisons = overall_passed + overall_failed

    for field in fields_to_check:
        passed = total_passed[field]
        failed = total_failed[field]

        accuracy = passed / successful_tickets * 100

        print(f"\nField: {field}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Accuracy: {accuracy:.2f}%")

    print("\n---------- OVERALL RESULTS ----------")
    print(f"Total comparisons: {total_comparisons}")
    print(f"Passed: {overall_passed}")
    print(f"Failed: {overall_failed}")

    if total_comparisons:
        overall_accuracy = overall_passed / total_comparisons * 100
        print(f"Overall accuracy: {overall_accuracy:.2f}%")

    print("\n=======================================")


if __name__ == "__main__":
    evaluate_tickets()
