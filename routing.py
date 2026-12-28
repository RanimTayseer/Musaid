
from schemas import TriageResult


def determine_route(
    triage: TriageResult,
    search_results: list[dict],
    ticket_id: str | None = None,
) -> str:

    # Sensitive information requires careful human handling
    if triage.contains_pii:
        return "hand_off"

    # Unclear requests must be handled by a human
    if triage.confidence < 0.60:
        return "hand_off"

    if triage.missing_info:
        return "hand_off"

    # Possible major incident
    if (
        triage.impact.value in {"department", "organisation"}
        and triage.urgency.value == "high"
    ):
        return "hand_off"

    # Account-related requests require human review
    if triage.subcategory == "password_reset":
        return "hand_off"

    # Repeated shared printer problems require technical intervention
    if (
        triage.category.value == "printing"
        and triage.impact.value == "team"
        and triage.urgency.value == "high"
    ):
        return "create_ticket"

    # No relevant current knowledge article
    if not search_results:
        return "create_ticket"

    # Check whether at least one result is sufficiently relevant
    relevant_results = [
        result
        for result in search_results
        if result.get("score", 0) >= 0.05
    ]

    if not relevant_results:
        return "create_ticket"

    # Knowledge-based self-service
    return "self_serve"


if __name__ == "__main__":

    test_result = TriageResult(
        language="en",
        category="account",
        subcategory="password_reset",
        impact="individual",
        urgency="high",
        priority="P3",
        contains_pii=False,
        summary="User requested a password reset.",
        confidence=0.95,
        missing_info=[],
    )

    route = determine_route(test_result, [])

    print("Test subcategory: password_reset")
    print("Expected route: hand_off")
    print("Actual route:", route)

    assert route == "hand_off"
    print("PASS: Password reset correctly routed to human review.")

    policy_test = TriageResult(
        language="en",
        category="account",
        subcategory="policy_question",
        impact="individual",
        urgency="low",
        priority="P4",
        contains_pii=False,
        summary="User asked about the password policy.",
        confidence=0.95,
        missing_info=[],
    )

    policy_route = determine_route(
        policy_test,
        [{"article_id": "KB-003", "score": 0.25}],
    )

    print("\nTest subcategory: policy_question")
    print("Expected route: self_serve")
    print("Actual route:", policy_route)

    assert policy_route == "self_serve"
    print("PASS: Policy question correctly routed to self-service.")

    printer_test = TriageResult(
        language="en",
        category="printing",
        subcategory="paper_jam",
        impact="team",
        urgency="high",
        priority="P2",
        contains_pii=False,
        summary="Shared printer repeatedly jams and causes queues.",
        confidence=0.95,
        missing_info=[],
    )

    printer_route = determine_route(
        printer_test,
        [{"article_id": "KB-018", "score": 0.30}],
    )

    print("\nTest subcategory: paper_jam")
    print("Expected route: create_ticket")
    print("Actual route:", printer_route)

    assert printer_route == "create_ticket"
    print("PASS: Repeated shared printer problem correctly routed to ticket creation.")

    no_article_test = TriageResult(
        language="en",
        category="software",
        subcategory="application_error",
        impact="individual",
        urgency="medium",
        priority="P3",
        contains_pii=False,
        summary="User reports an application error.",
        confidence=0.95,
        missing_info=[],
    )

    no_article_route = determine_route(no_article_test, [])

    print("\nTest: No knowledge articles found")
    print("Expected route: create_ticket")
    print("Actual route:", no_article_route)

    assert no_article_route == "create_ticket"
    print("PASS: Missing knowledge correctly routed to ticket creation.")

    # Test low relevance score
    low_score_route = determine_route(
        policy_test,
        [{"article_id": "KB-003", "score": 0.02}],
    )

    print("\nTest: Low relevance score")
    print("Expected route: create_ticket")
    print("Actual route:", low_score_route)

    assert low_score_route == "create_ticket"
    print("PASS: Low relevance result correctly routed to ticket creation.")
