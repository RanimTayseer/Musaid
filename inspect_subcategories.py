
from datasets import load_tickets

TARGET_IDS = [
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

tickets = load_tickets()

for ticket in tickets:
    if ticket["ticket_id"] in TARGET_IDS:
        print("\n" + "=" * 50)
        print("TICKET:", ticket["ticket_id"])
        print("SUBJECT:", ticket["subject"])
        print("BODY:", ticket["body"])
        print(
            "EXPECTED SUBCATEGORY:",
            ticket["answer_key"]["subcategory"]
        )
