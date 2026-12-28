
import json
from pathlib import Path

from schemas import Ticket


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
)

TICKETS_FILE = DATA_DIR / "tickets_open.json"
BLIND_FILE = DATA_DIR / "trainer_only" / "tickets_blind.json"


def read_json_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Tickets data must be a list.")

    return data


def load_tickets():
    """Load open training tickets only."""
    return read_json_file(TICKETS_FILE)


def validate_all_tickets():
    """Validate open and blind tickets without displaying ticket content."""

    open_tickets = read_json_file(TICKETS_FILE)
    blind_tickets = read_json_file(BLIND_FILE)

    all_tickets = open_tickets + blind_tickets

    valid_count = 0
    errors = []

    seen_ids = set()

    for index, ticket_data in enumerate(all_tickets):
        ticket_id = (
            ticket_data.get("ticket_id", f"UNKNOWN-{index}")
            if isinstance(ticket_data, dict)
            else f"INVALID-{index}"
        )

        try:
            ticket = Ticket.model_validate(ticket_data)

            if ticket.ticket_id in seen_ids:
                raise ValueError("Duplicate ticket ID.")

            seen_ids.add(ticket.ticket_id)
            valid_count += 1

        except Exception as error:
            if hasattr(error, "errors"):
                details = error.errors(include_input=False)
                for detail in details:
                    errors.append(
                        f"{ticket_id}: {detail['loc']} - {detail['msg']}"
                    )
            else:
                errors.append(f"{ticket_id}: {type(error).__name__}")

    print(f"Open tickets: {len(open_tickets)}")
    print(f"Blind tickets: {len(blind_tickets)}")
    print(f"Total tickets: {len(all_tickets)}")
    print(f"Valid tickets: {valid_count}")
    print(f"Invalid tickets: {len(all_tickets) - valid_count}")

    if errors:
        print("\nValidation errors:")
        for error in errors:
            print(error)
    else:
        print("\nALL TICKETS PASSED VALIDATION!")


if __name__ == "__main__":
    validate_all_tickets()
