
from unittest.mock import patch

from schemas import TriageResult
import agent


result = TriageResult(
    language="en",
    category="network",
    subcategory="outage",
    impact="organisation",
    urgency="high",
    priority="P1",
    contains_pii=False,
    summary="Network outage affecting the entire organisation.",
    confidence=0.98,
    missing_info=[],
)

ticket = {
    "ticket_id": "TEST-MAJOR-OUTAGE"
}

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=[],
    ):
        output = agent.process_ticket(ticket)

assert output["route"] == "hand_off"

print("PASS: Major outage was handed off.")
