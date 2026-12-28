
from unittest.mock import patch

from schemas import TriageResult
import agent

result = TriageResult(
    language="en",
    category="network",
    subcategory="vpn",
    impact="individual",
    urgency="high",
    priority="P3",
    contains_pii=False,
    summary="VPN connection failure.",
    confidence=0.95,
    missing_info=[],
)

ticket = {"ticket_id": "TEST-VPN"}

fake_articles = [
    {"article_id": "KB-011", "score": 0.25}
]

with patch("agent.triage_ticket", return_value=result):
    with patch(
        "agent.tools.search_knowledge",
        return_value=fake_articles,
    ) as search_mock:

        output = agent.process_ticket(ticket)

        search_mock.assert_called_once()

assert output["route"] == "self_serve"
assert len(output["search_results"]) == 1

print("PASS: Non-PII ticket reached knowledge search.")
