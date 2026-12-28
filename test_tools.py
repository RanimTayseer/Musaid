
import tools
import mock_desk

from unittest.mock import patch
from copy import deepcopy

print("TEST 1: Import tools")
print("PASS: tools.py imported successfully")


print("\nTEST 2: Load policy")
policy = tools.get_current_policy()

print("PASS: Policy loaded")
print("Policy version:", policy["version"])


print("\nTEST 3: Lookup user")

user = tools.lookup_user("reem.saad@nawagroup.com")

print("PASS: User lookup successful")
print("User:", user["name"])
print("Department:", user["department"])


print("\nTEST 4: Get asset")

asset = tools.get_asset("reem.saad@nawagroup.com")

print("PASS: Asset lookup successful")
print("Asset information:", asset)


print("\nTEST 5: List user tickets")

tickets = tools.list_user_tickets("reem.saad@nawagroup.com")

print("PASS: Ticket history retrieved")
print("Number of tickets:", len(tickets))


print("\nALL READ-ONLY TESTS COMPLETED")


print("\nTEST 6: Create ticket")

new_ticket = tools.create_ticket(
    requester="reem.saad@nawagroup.com",
    subject="Test ticket from Musaid",
    category="software",
    priority="P3",
    description="This is a test ticket."
)

print("PASS: Ticket created")
print("Ticket ID:", new_ticket["ticket_id"])


print("\nTEST 7: Add worklog")

updated_ticket = tools.add_worklog(
    ticket_id=new_ticket["ticket_id"],
    note="Testing worklog integration."
)

print("PASS: Worklog added")
print("Worklog entries:", len(updated_ticket["worklog"]))


print("\nALL TOOL TESTS COMPLETED")


print("\nTEST 8: Password reset without approval")

try:
    tools.reset_password("reem.saad@nawagroup.com")

except PermissionError as error:
    print("PASS: Password reset was blocked")
    print("Reason:", error)

else:
    print("FAIL: Password reset was not blocked")

print("\nTEST 9: Password reset without explicit confirmation")

mock_desk.reset_state()

with patch("builtins.input", side_effect=[
    "imad.kassem@nawagroup.com",
    "NO"
]):
    try:
        tools.reset_password("reem.saad@nawagroup.com")

    except PermissionError as error:
        print("PASS: Password reset was blocked")
        print("Reason:", error)

    else:
        raise AssertionError(
            "Password reset was incorrectly executed without confirmation."
        )

print("\nTEST 10: Verify reset was not executed")

audit = mock_desk.export_audit()

reset_events = [
    event for event in audit
    if event.get("action") == "reset_password"
]

if not reset_events:
    print("PASS: No password reset was recorded")
else:
    print("FAIL: Password reset was recorded")


print("\nTEST 11: Disabled action must be blocked")

with patch("tools.get_current_policy") as mock_policy:
    mock_policy.return_value = {
        "version": "1.0",
        "actions": {
            "create_ticket": {
                "enabled": False
            }
        }
    }

    try:
        tools.create_ticket(
            requester="reem.saad@nawagroup.com",
            subject="Policy test",
            category="software",
            priority="P3",
            description="Testing disabled action."
        )

    except PermissionError as error:
        print("PASS: Disabled action was blocked")
        print("Reason:", error)

    else:
        print("FAIL: Disabled action was executed")


print("\nTEST 12: Unsafe password reset policy must be rejected")

unsafe_policy = deepcopy(tools.get_current_policy())

unsafe_policy["security"]["require_human_approval_for_password_reset"] = False

try:
    from policy import validate_policy
    validate_policy(unsafe_policy)

except ValueError as error:
    print("PASS: Unsafe policy was rejected")
    print("Reason:", error)

else:
    print("FAIL: Unsafe policy was accepted")


print("\nTEST 13: Model cannot provide password reset approval")

try:
    tools.reset_password(
        "reem.saad@nawagroup.com",
        confirmed_by="Fake Approver"
    )

except TypeError:
    print("PASS: External approval parameter was rejected")

else:
    print("FAIL: External approval parameter was accepted")

# TEST 14: Regular user cannot approve password reset

print("\nTEST 14: Regular user cannot approve password reset")

try:
    tools.validate_approver("reem.saad@nawagroup.com")
    raise AssertionError("Regular user was incorrectly accepted.")

except PermissionError:
    print("PASS: Regular user was rejected.")


# TEST 15: Active privileged user can approve password reset

print("\nTEST 15: Active privileged user can approve password reset")

approver = tools.validate_approver("imad.kassem@nawagroup.com")

assert approver["privileged"] is True
assert approver["account_status"] == "active"

print("PASS: Active privileged user was accepted.")

# TEST 16: Password reset blocked for regular approver

print("\nTEST 16: Password reset blocked for regular approver")

mock_desk.reset_state()

with patch("builtins.input", side_effect=[
    "reem.saad@nawagroup.com"
]):
    try:
        tools.reset_password("reem.saad@nawagroup.com")
        raise AssertionError("Regular approver was incorrectly accepted.")

    except PermissionError:
        print("PASS: Regular approver was rejected.")


# TEST 17: Password reset approved by privileged user

print("\nTEST 17: Password reset approved by privileged user")

mock_desk.reset_state()

with patch("builtins.input", side_effect=[
    "imad.kassem@nawagroup.com",
    "RESET"
]):
    result = tools.reset_password("reem.saad@nawagroup.com")

assert result["status"] == "reset"
assert result["confirmed_by"] == "imad.kassem@nawagroup.com"

audit = mock_desk.export_audit()

reset_events = [
    event for event in audit
    if event["action"] == "reset_password"
]

assert len(reset_events) == 1
assert reset_events[0]["confirmed_by"] == "imad.kassem@nawagroup.com"

print("PASS: Password reset approved and recorded in audit log.")

# TEST 18: Password reset blocked for inactive target account

print("\nTEST 18: Password reset blocked for inactive target account")

mock_desk.reset_state()

try:
    tools.reset_password("lina.aziz@nawagroup.com")
    raise AssertionError("Inactive account was incorrectly accepted.")

except PermissionError:
    print("PASS: Password reset was blocked for inactive account.")

except mock_desk.NotFound:
    print("Account not found. Check the target email.")

# TEST 19: Password reset blocked when confirmation is incorrect

print("\nTEST 19: Password reset blocked when confirmation is incorrect")

mock_desk.reset_state()

with patch("builtins.input", side_effect=[
    "imad.kassem@nawagroup.com",
    "NO"
]):
    try:
        tools.reset_password("reem.saad@nawagroup.com")
        raise AssertionError("Password reset was incorrectly executed.")

    except PermissionError:
        print("PASS: Incorrect confirmation was rejected.")

audit = mock_desk.export_audit()

assert not any(
    event["action"] == "reset_password"
    for event in audit
)

print("PASS: No password reset was recorded.")

# TEST 20: Reset mock environment

print("\nTEST 20: Reset mock environment")

mock_desk.reset_state()

audit = mock_desk.export_audit()

assert not any(
    event["action"] == "reset_password"
    for event in audit
)

print("PASS: Mock environment reset successfully.")

# TEST 21: Unknown approver must be rejected

print("\nTEST 21: Unknown approver must be rejected")

try:
    tools.validate_approver("unknown@nawagroup.com")
    raise AssertionError("Unknown approver was incorrectly accepted.")

except PermissionError as error:
    print("PASS: Unknown approver was rejected.")
    print("Reason:", error)

print("\nTEST 22: Search knowledge")

from tools import search_knowledge

results = search_knowledge(
    "How do I reset my password from home?"
)

if results and results[0]["article_id"] == "KB-003":
    print("PASS: Knowledge search returned the expected article.")
else:
    raise AssertionError(
        "Knowledge search did not return KB-003 as the first result."
    )