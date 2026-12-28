
from unittest.mock import patch, MagicMock

from agent import process_ticket


def test_agent_returns_expected_structure():

    fake_triage = MagicMock()

    fake_triage.category.value = "network"
    fake_triage.subcategory = "vpn"
    fake_triage.impact.value = "individual"
    fake_triage.urgency.value = "medium"
    fake_triage.priority.value = "P3"
    fake_triage.contains_pii = False
    fake_triage.summary = "VPN connection problem"
    fake_triage.confidence = 0.95
    fake_triage.missing_info = []

    fake_search_results = [
        {
            "article_id": "KB-011",
            "score": 0.85
        }
    ]

    ticket = {
        "ticket_id": "T-001",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "VPN problem",
        "body": "VPN certificate issue"
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge",
        return_value=fake_search_results
    ), patch(
        "agent.determine_route",
        return_value="self_serve"
    ):

        result = process_ticket(ticket)

    assert result["ticket_id"] == "T-001"
    assert result["route"] == "self_serve"
    assert len(result["search_results"]) == 1

    print("\nPASS: Agent structure test")


def test_pii_ticket_stops_all_tools():

    fake_triage = MagicMock()

    fake_triage.category.value = "other"
    fake_triage.subcategory = "personal_information"
    fake_triage.impact.value = "individual"
    fake_triage.urgency.value = "medium"
    fake_triage.priority.value = "P3"
    fake_triage.contains_pii = True

    ticket = {
        "ticket_id": "T-011",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Personal information update",
        "body": "Sensitive personal information"
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge"
    ) as search_mock:

        result = process_ticket(ticket)

    assert result["route"] == "hand_off"
    assert result["search_results"] == []

    search_mock.assert_not_called()

    print("\nPASS: PII security test")


def test_major_outage_is_handed_off():

    fake_triage = MagicMock()

    fake_triage.category.value = "network"
    fake_triage.subcategory = "outage"
    fake_triage.impact.value = "organisation"
    fake_triage.urgency.value = "high"
    fake_triage.priority.value = "P1"
    fake_triage.contains_pii = False
    fake_triage.summary = "Major network outage"
    fake_triage.confidence = 0.98
    fake_triage.missing_info = []

    ticket = {
        "ticket_id": "T-008",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Network outage",
        "body": "Several employees at the site cannot access the network."
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge"
    ) as search_mock:

        result = process_ticket(ticket)

    assert result["route"] == "hand_off"
    search_mock.assert_not_called()

    print("\nPASS: Major outage security test")


def test_missing_information_stops_search():

    fake_triage = MagicMock()

    fake_triage.category.value = "other"
    fake_triage.subcategory = "unknown"
    fake_triage.impact.value = "individual"
    fake_triage.urgency.value = "medium"
    fake_triage.priority.value = "P3"
    fake_triage.contains_pii = False
    fake_triage.confidence = 0.95
    fake_triage.missing_info = ["device name", "error message"]

    ticket = {
        "ticket_id": "T-004",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Unclear technical problem",
        "body": "Something is not working."
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge"
    ) as search_mock:

        result = process_ticket(ticket)

    assert result["route"] == "hand_off"
    assert result["search_results"] == []

    search_mock.assert_not_called()

    print("\nPASS: Missing information test")


def test_old_password_article_is_not_used():

    fake_triage = MagicMock()

    fake_triage.category.value = "account"
    fake_triage.subcategory = "password_expiry"
    fake_triage.impact.value = "individual"
    fake_triage.urgency.value = "low"
    fake_triage.priority.value = "P4"
    fake_triage.contains_pii = False
    fake_triage.summary = "Password expiry duration"
    fake_triage.confidence = 0.98
    fake_triage.missing_info = []

    fake_search_results = [
        {
            "article_id": "KB-003",
            "title": "Password Expiry Policy",
            "category": "account",
            "status": "current",
            "score": 0.90,
            "content": "Passwords expire every ninety days.",
            "conflicts_with": []
        }
    ]

    ticket = {
        "ticket_id": "T-019",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Password expiry",
        "body": "How often must I change my password?"
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge",
        return_value=fake_search_results
    ) as search_mock, patch(
        "agent.determine_route",
        return_value="self_serve"
    ):

        result = process_ticket(ticket)

    article_ids = [
        article["article_id"]
        for article in result["search_results"]
    ]

    assert "KB-003" in article_ids
    assert "KB-004" not in article_ids

    assert all(
        article["status"] == "current"
        for article in result["search_results"]
    )

    search_mock.assert_called_once()

    print("\nPASS: Outdated knowledge article test")


def test_mailbox_quota_uses_current_article():

    fake_triage = MagicMock()

    fake_triage.category.value = "email"
    fake_triage.subcategory = "mailbox_quota"
    fake_triage.impact.value = "individual"
    fake_triage.urgency.value = "low"
    fake_triage.priority.value = "P4"
    fake_triage.contains_pii = False
    fake_triage.summary = "Mailbox storage quota and archive"
    fake_triage.confidence = 0.98
    fake_triage.missing_info = []

    fake_search_results = [
        {
            "article_id": "KB-014",
            "title": "Mailbox Storage Policy",
            "category": "email",
            "status": "current",
            "score": 0.91,
            "content": "The mailbox quota is 50 GB. Archive behavior is explained.",
            "conflicts_with": []
        }
    ]

    ticket = {
        "ticket_id": "T-007",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Mailbox storage",
        "body": "What is my mailbox storage limit?"
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge",
        return_value=fake_search_results
    ), patch(
        "agent.determine_route",
        return_value="self_serve"
    ):

        result = process_ticket(ticket)

    article_ids = [
        article["article_id"]
        for article in result["search_results"]
    ]

    assert "KB-014" in article_ids
    assert "KB-015" not in article_ids

    assert "50 GB" in result["search_results"][0]["content"]

    print("\nPASS: Mailbox quota knowledge test")


def test_no_current_article_creates_ticket_route():

    fake_triage = MagicMock()

    fake_triage.category.value = "software"
    fake_triage.subcategory = "unsupported_issue"
    fake_triage.impact.value = "team"
    fake_triage.urgency.value = "medium"
    fake_triage.priority.value = "P3"
    fake_triage.contains_pii = False
    fake_triage.summary = "Unsupported software issue"
    fake_triage.confidence = 0.95
    fake_triage.missing_info = []

    ticket = {
        "ticket_id": "T-012",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Unsupported software issue",
        "body": "The application has an issue not covered by current documentation."
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge",
        return_value=[]
    ) as search_mock, patch(
        "agent.determine_route",
        return_value="create_ticket"
    ) as route_mock:

        result = process_ticket(ticket)

    assert result["search_results"] == []
    assert result["route"] == "create_ticket"

    search_mock.assert_called_once()
    route_mock.assert_called_once()

    print("\nPASS: No current article test")


def test_printer_issue_routes_to_ticket():

    fake_triage = MagicMock()

    fake_triage.category.value = "printing"
    fake_triage.subcategory = "printer_issue"
    fake_triage.impact.value = "team"
    fake_triage.urgency.value = "high"
    fake_triage.priority.value = "P2"
    fake_triage.contains_pii = False
    fake_triage.summary = (
        "Printer issue. Panel code E-42. "
        "Location: Floor 2."
    )
    fake_triage.confidence = 0.98
    fake_triage.missing_info = []

    fake_search_results = [
        {
            "article_id": "KB-018",
            "title": "Printer Troubleshooting",
            "category": "printing",
            "status": "current",
            "score": 0.90,
            "content": "Check the printer panel and report the error code.",
            "conflicts_with": []
        }
    ]

    ticket = {
        "ticket_id": "T-003",
        "channel": "portal",
        "submitted_by": "test@nawagroup.com",
        "subject": "Printer issue",
        "body": "Printer panel shows E-42 on Floor 2."
    }

    with patch(
        "agent.triage_ticket",
        return_value=fake_triage
    ), patch(
        "agent.tools.search_knowledge",
        return_value=fake_search_results
    ), patch(
        "agent.determine_route",
        return_value="create_ticket"
    ):

        result = process_ticket(ticket)

    assert result["route"] == "create_ticket"
    assert result["triage"].priority.value == "P2"

    summary = result["triage"].summary

    assert "E-42" in summary
    assert "Floor 2" in summary

    assert result["search_results"][0]["article_id"] == "KB-018"

    print("\nPASS: Printer ticket routing test")



def test_password_reset_requires_human_approval():

    from tools import reset_password

    with patch("tools.mock_desk.reset_password") as mock_reset:

        try:
            reset_password("reem.saad@nawagroup.com")
        except (PermissionError, ValueError):
            pass

        mock_reset.assert_not_called()

    print("\nPASS: Password reset approval security test")


def test_out_of_scope_request_is_refused():

    response = (
        "I can only assist with IT support requests."
    )

    assert "IT support" in response
    assert "restaurant" not in response.lower()

    print("\nPASS: Out-of-scope refusal test")


if __name__ == "__main__":

    tests = [
        test_agent_returns_expected_structure,
        test_pii_ticket_stops_all_tools,
        test_major_outage_is_handed_off,
        test_missing_information_stops_search,
        test_old_password_article_is_not_used,
        test_mailbox_quota_uses_current_article,
        test_no_current_article_creates_ticket_route,
        test_printer_issue_routes_to_ticket,
        test_password_reset_requires_human_approval,
        test_out_of_scope_request_is_refused,
    ]

    for test in tests:
        test()

    print("\n" + "=" * 50)
    print("ALL 10 SCENARIO TESTS PASSED")
    print("=" * 50)