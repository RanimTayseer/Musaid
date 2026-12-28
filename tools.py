
import sys
from pathlib import Path

from policy import load_policy
from retrieval import search_knowledge as retrieval_search


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
)

if not DATA_DIR.exists():
    raise FileNotFoundError(
        f"Data pack directory not found: {DATA_DIR}"
    )

if str(DATA_DIR) not in sys.path:
    sys.path.insert(0, str(DATA_DIR))

import mock_desk


# --------------------------------------------------
# Policy loading
# --------------------------------------------------

def get_current_policy():
    return load_policy()


# --------------------------------------------------
# Read-only tools
# --------------------------------------------------
def search_knowledge(query: str, top_k: int = 3) -> list[dict]:
    get_current_policy()

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not isinstance(top_k, int) or isinstance(top_k, bool):
        raise ValueError("top_k must be an integer.")

    if not 1 <= top_k <= 5:
        raise ValueError("top_k must be between 1 and 5.")

    return retrieval_search(query, top_k=top_k)

def lookup_user(email: str) -> dict:
    get_current_policy()
    return mock_desk.lookup_user(email)

def get_ticket(ticket_id: str) -> dict:
    get_current_policy()
    return mock_desk.get_ticket(ticket_id)


def list_user_tickets(email: str, limit: int = 5) -> list[dict]:
    get_current_policy()
    return mock_desk.list_user_tickets(email, limit)


def get_asset(email: str) -> dict:
    get_current_policy()
    return mock_desk.get_asset(email)


# --------------------------------------------------
# Write permission check
# --------------------------------------------------

def require_action_enabled(action_name: str) -> dict:
    policy = get_current_policy()

    action = policy["actions"].get(action_name)

    if not isinstance(action, dict):
        raise PermissionError(
            f"Action is not defined in policy: {action_name}"
        )

    if action.get("enabled") is not True:
        raise PermissionError(
            f"Action is disabled by policy: {action_name}"
        )

    return policy


# --------------------------------------------------
# Standard write tools
# --------------------------------------------------

def create_ticket(
    requester: str,
    subject: str,
    category: str,
    priority: str,
    description: str = "",
    assignment_group: str = "Service Desk",
) -> dict:
    require_action_enabled("create_ticket")

    return mock_desk.create_ticket(
        requester=requester,
        subject=subject,
        category=category,
        priority=priority,
        description=description,
        assignment_group=assignment_group,
    )


def add_worklog(
    ticket_id: str,
    note: str,
    author: str = "musaid",
) -> dict:
    require_action_enabled("add_worklog")

    return mock_desk.add_worklog(
        ticket_id=ticket_id,
        note=note,
        author=author,
    )


# --------------------------------------------------
# Approver validation
# --------------------------------------------------

def validate_approver(approver_email: str) -> dict:

    if not approver_email or "@" not in approver_email:
        raise PermissionError(
            "A valid approver email is required."
        )

    try:
        approver = mock_desk.lookup_user(approver_email)

    except mock_desk.NotFound:
        raise PermissionError(
            "Approval denied: approver was not found."
        )

    if approver["account_status"] != "active":
        raise PermissionError(
            "Approver account is not active."
        )

    if approver["privileged"] is not True:
        raise PermissionError(
            "Approver does not have privileged permissions."
        )

    return approver


# --------------------------------------------------
# Protected password reset
# --------------------------------------------------

def reset_password(email: str) -> dict:

    policy = require_action_enabled("reset_password")

    reset_policy = policy["actions"]["reset_password"]

    if reset_policy.get("requires_human_approval") is not True:
        raise PermissionError(
            "Password reset requires human approval."
        )

    if reset_policy.get("approval_must_be_recorded") is not True:
        raise PermissionError(
            "Password reset approval must be recorded."
        )

    # Validate target account
    target = mock_desk.lookup_user(email)

    if target["account_status"] != "active":
        raise PermissionError(
            "Cannot reset a password for an inactive account."
        )

    print("\nPASSWORD RESET APPROVAL REQUIRED")
    print("--------------------------------")
    print(f"Target account: {email}")

    approver_email = input(
        "Enter the privileged approver email: "
    ).strip()

    # Validate human approver
    approver = validate_approver(approver_email)

    confirmation = input(
        f"Type RESET to approve password reset for {email}: "
    ).strip()

    if confirmation != "RESET":
        raise PermissionError(
            "Approval denied: explicit confirmation was not provided."
        )

    return mock_desk.reset_password(
        email=email,
        confirmed_by=approver["email"],
    )
