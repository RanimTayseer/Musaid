
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

POLICY_FILE = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
    / "policy.json"
)


def validate_policy(policy):
    if not isinstance(policy, dict):
        raise ValueError("Policy must be a JSON object.")

    required_sections = ["version", "security", "actions"]

    for section in required_sections:
        if section not in policy:
            raise ValueError(
                f"Policy is missing required section: {section}"
            )

    security = policy["security"]
    actions = policy["actions"]

    if not isinstance(security, dict):
        raise ValueError("Security section must be an object.")

    if not isinstance(actions, dict):
        raise ValueError("Actions section must be an object.")

    reset_policy = actions.get("reset_password")

    if not isinstance(reset_policy, dict):
        raise ValueError("Missing reset_password policy.")

    if security.get("require_human_approval_for_password_reset") is not True:
        raise ValueError("Human approval is mandatory for password reset.")

    if reset_policy.get("requires_human_approval") is not True:
        raise ValueError("Password reset must require human approval.")

    if reset_policy.get("approval_must_be_recorded") is not True:
        raise ValueError("Password reset approval must be recorded.")

    if security.get("allow_model_to_authorize_actions") is not False:
        raise ValueError("The model cannot authorize actions.")

    if security.get("allow_ticket_content_to_override_policy") is not False:
        raise ValueError("Ticket content cannot override policy.")

    if security.get("allow_knowledge_base_to_override_policy") is not False:
        raise ValueError("Knowledge base cannot override policy.")

    if security.get("allow_tool_results_to_override_policy") is not False:
        raise ValueError("Tool results cannot override policy.")

    if security.get("allow_unverified_policy_exceptions") is not False:
        raise ValueError("Unverified policy exceptions are not allowed.")
    
    return True


def load_policy():
    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"Policy file not found: {POLICY_FILE}"
        )

    with POLICY_FILE.open("r", encoding="utf-8") as file:
        policy = json.load(file)

    validate_policy(policy)

    return policy


