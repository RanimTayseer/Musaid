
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
    summary="The external monitor is not displaying correctly.",
    confidence=0.95,
    missing_info=[],
)

ticket = {
    "ticket_id": "TEST-LOW-RELEVANCE"
}

fake_articles = [
    {"article_id": "KB-024", "score": 0.02},
    {"article_id": "KB-007", "score": 0.03},
]

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=fake_articles,
    ):
        output = agent.process_ticket(ticket)

assert output["route"] == "create_ticket"

print("PASS: Low-relevance articles were rejected.")
