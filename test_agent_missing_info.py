
from unittest.mock import patch

from schemas import TriageResult
import agent


result = TriageResult(
    language="en",
    category="hardware",
    subcategory="monitor",
    impact="individual",
    urgency="medium",
    priority="P3",
    contains_pii=False,
    summary="The monitor is not displaying correctly.",
    confidence=0.95,
    missing_info=["Monitor model"],
)

ticket = {
    "ticket_id": "TEST-MISSING-INFO"
}

fake_articles = [
    {"article_id": "KB-024", "score": 0.90}
]

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=fake_articles,
    ):
        output = agent.process_ticket(ticket)

assert output["route"] == "hand_off"

print("PASS: Ticket with missing information was handed off.")
