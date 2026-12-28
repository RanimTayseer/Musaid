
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
    summary="External monitor is not working.",
    confidence=0.95,
    missing_info=[],
)

ticket = {"ticket_id": "TEST-MONITOR"}

with patch("agent.triage_ticket", return_value=result):
    with patch("agent.tools.search_knowledge", return_value=[]):
        output = agent.process_ticket(ticket)

assert output["route"] == "create_ticket"
assert output["search_results"] == []

print("PASS: No relevant articles resulted in create_ticket.")
