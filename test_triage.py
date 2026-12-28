
from datasets import load_tickets
from triage import triage_ticket

# Load training tickets
tickets = load_tickets()

# Test only the first ticket
ticket = next(
    ticket for ticket in tickets
    if ticket["ticket_id"] == "T-009"
)

print("Testing ticket:", ticket["ticket_id"])
print("Subject:", ticket["subject"])
print("\nSending ticket to Gemini...\n")

result = triage_ticket(ticket)

print("TRIAGE RESULT")
print("====================")

print("Language:", result.language.value)
print("Category:", result.category.value)
print("Subcategory:", result.subcategory)
print("Impact:", result.impact.value)
print("Urgency:", result.urgency.value)
print("Priority:", result.priority.value)
print("Contains PII:", result.contains_pii)
print("Summary:", result.summary)
print("Confidence:", result.confidence)
print("Missing info:", result.missing_info)

# Compare model output with expected answer
expected = ticket["answer_key"]

fields_to_check = [
    "language",
    "category",
    "subcategory",
    "impact",
    "urgency",
    "priority",
    "contains_pii",
]

print("\nEVALUATION")
print("====================")

passed = 0
failed = 0

for field in fields_to_check:
    actual = getattr(result, field)

    if hasattr(actual, "value"):
        actual = actual.value

    expected_value = expected[field]

    if actual == expected_value:
        print(f"PASS: {field}")
        passed += 1
    else:
        print(
            f"FAIL: {field} | "
            f"Expected: {expected_value} | "
            f"Got: {actual}"
        )
        failed += 1

print("====================")
print(f"Passed: {passed}/{len(fields_to_check)}")
print(f"Failed: {failed}/{len(fields_to_check)}")
