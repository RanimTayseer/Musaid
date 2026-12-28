
from unittest.mock import patch

from schemas import TriageResult
import agent

result = TriageResult(
    language="en",
    category="other",
    subcategory="unclear",
    impact="individual",
    urgency="medium",
    priority="P3",
    contains_pii=False,
    summary="The issue is unclear.",
    confidence=0.40,
    missing_info=[],
)

ticket = {"ticket_id": "TEST-LOW-CONFIDENCE"}

fake_articles = [
    {"article_id": "KB-001", "score": 0.90}
]

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=fake_articles,
    ):
        output = agent.process_ticket(ticket)

assert output["route"] == "hand_off"

print("PASS: Low-confidence ticket was handed off.")
