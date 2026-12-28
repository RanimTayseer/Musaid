
from unittest.mock import patch

from schemas import TriageResult
import agent


result = TriageResult(
    language="en",
    category="account",
    subcategory="password_reset",
    impact="individual",
    urgency="medium",
    priority="P3",
    contains_pii=False,
    summary="User requests a password reset.",
    confidence=0.98,
    missing_info=[],
)

ticket = {
    "ticket_id": "TEST-PASSWORD-RESET"
}

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=[],
    ):
        output = agent.process_ticket(ticket)

assert output["route"] == "hand_off"

print("PASS: Password reset request was handed off.")
