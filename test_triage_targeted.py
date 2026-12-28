from datasets import load_tickets
from triage import triage_ticket


TARGET_TICKETS = [
    "T-002",
    "T-005",
    "T-006",
    "T-010",
    "T-014",
    "T-015",
    "T-016",
    "T-018",
    "T-020",
]

FIELDS_TO_CHECK = [
    "language",
    "category",
    "subcategory",
    "impact",
    "urgency",
    "priority",
    "contains_pii",
]


def evaluate_targeted_tickets():
    tickets = load_tickets()

    selected_tickets = [
        ticket for ticket in tickets
        if ticket["ticket_id"] in TARGET_TICKETS
    ]

    found_ids = {ticket["ticket_id"] for ticket in selected_tickets}
    missing_ids = set(TARGET_TICKETS) - found_ids

    if missing_ids:
        raise ValueError(
            f"Tickets not found: {sorted(missing_ids)}"
        )

    total_passed = 0
    total_failed = 0
    error_tickets = 0

    print("MUSAID TARGETED TRIAGE EVALUATION")
    print("=" * 45)

    for ticket in selected_tickets:
        ticket_id = ticket["ticket_id"]

        print(f"\nTesting {ticket_id}...")

        try:
            result = triage_ticket(ticket)

        except Exception as error:
            error_tickets += 1
            print(f"REQUEST ERROR: {type(error).__name__}")
            continue

        expected = ticket["answer_key"]

        ticket_passed = 0

        for field in FIELDS_TO_CHECK:
            actual = getattr(result, field)

            if hasattr(actual, "value"):
                actual = actual.value

            expected_value = expected[field]

            if actual == expected_value:
                ticket_passed += 1
                total_passed += 1
                print(f"  PASS: {field}")

            else:
                total_failed += 1
                print(
                    f"  FAIL: {field} | "
                    f"Expected: {expected_value} | "
                    f"Got: {actual}"
                )

        print(
            f"Ticket result: "
            f"{ticket_passed}/{len(FIELDS_TO_CHECK)} passed"
        )

    print("\n" + "=" * 45)
    print("FINAL REPORT")
    print("=" * 45)

    print(f"Tickets tested: {len(selected_tickets)}")
    print(f"Request errors: {error_tickets}")
    print(f"Passed comparisons: {total_passed}")
    print(f"Failed comparisons: {total_failed}")

    total = total_passed + total_failed

    if total:
        accuracy = total_passed / total * 100
        print(f"Overall field accuracy: {accuracy:.2f}%")

    print("=" * 45)


if __name__ == "__main__":
    evaluate_targeted_tickets()