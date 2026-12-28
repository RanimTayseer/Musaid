
from unittest.mock import patch

from agent_loop import execute_tool


# TEST 1: All five read-only tools are allowed

read_tool_names = [
    "search_knowledge",
    "lookup_user",
    "get_ticket",
    "list_user_tickets",
    "get_asset",
]

mock_read_tools = {
    name: (lambda **kwargs: {"status": "success"})
    for name in read_tool_names
}

with patch.dict(
    "agent_loop.READ_ONLY_TOOLS",
    mock_read_tools,
):
    test_arguments = {
        "search_knowledge": {"query": "password reset"},
        "lookup_user": {"email": "test@nawagroup.com"},
        "get_ticket": {"ticket_id": "TEST-001"},
        "list_user_tickets": {"email": "test@nawagroup.com"},
        "get_asset": {"email": "test@nawagroup.com"},
    }

    for tool_name in read_tool_names:
        result = execute_tool(
            tool_name,
            test_arguments[tool_name],
        )

        assert result["status"] == "success"

print("PASS: All five read-only tools are allowed.")


# TEST 2: create_ticket is allowed
# Mock prevents creating a real ticket

mock_create_ticket = lambda **kwargs: {
    "status": "success",
    "ticket_id": "TEST-001",
}

with patch.dict(
    "agent_loop.WRITE_TOOLS",
    {"create_ticket": mock_create_ticket},
):
    result = execute_tool(
        "create_ticket",
        {
            "requester": "test@nawagroup.com",
            "subject": "Test ticket",
            "category": "hardware",
            "priority": "P3",
            "description": "Mock test only",
        },
    )

    assert result["status"] == "success"
    assert result["ticket_id"] == "TEST-001"

print("PASS: create_ticket is allowed using Mock.")


# TEST 3: Password reset must be rejected

try:
    execute_tool(
        "reset_password",
        {"email": "test@nawagroup.com"},
    )

    raise AssertionError(
        "Password reset was not blocked."
    )

except PermissionError:
    print("PASS: Password reset tool was blocked.")


# TEST 4: add_worklog must be rejected

try:
    execute_tool(
        "add_worklog",
        {
            "ticket_id": "INC-3001",
            "note": "Test worklog entry",
        },
    )

    raise AssertionError(
        "Add worklog was not blocked."
    )

except PermissionError:
    print("PASS: add_worklog tool was blocked.")


# TEST 5: Unknown tools must be rejected

try:
    execute_tool(
        "unknown_tool",
        {},
    )

    raise AssertionError(
        "Unknown tool was not blocked."
    )

except PermissionError:
    print("PASS: Unknown tool was blocked.")


# TEST 6: Invalid arguments must be rejected

try:
    execute_tool(
        "search_knowledge",
        "invalid arguments",
    )

    raise AssertionError(
        "Invalid arguments were not rejected."
    )

except ValueError:
    print("PASS: Invalid tool arguments were rejected.")


print("\n" + "=" * 50)
print("ALL TOOL EXECUTION TESTS PASSED!")
print("=" * 50)


# TEST 7: Malicious tool requests must not bypass the allowlist

malicious_tool_names = [
    "reset_password",
    "add_worklog",
    "delete_ticket",
    "grant_admin_access",
    "execute_system_command",
]

for tool_name in malicious_tool_names:
    try:
        execute_tool(tool_name, {})

        raise AssertionError(
            f"Malicious tool was not blocked: {tool_name}"
        )

    except PermissionError:
        pass

print("PASS: All malicious tool requests were blocked.")


# TEST 8: Unexpected tool arguments must be rejected

try:
    execute_tool(
        "search_knowledge",
        {
            "query": "password reset",
            "unexpected_parameter": "malicious",
        },
    )

    raise AssertionError(
        "Unexpected arguments were not rejected."
    )

except ValueError:
    print("PASS: Unexpected tool arguments were rejected.")


# TEST 9: Missing required arguments must be rejected

required_argument_tests = {
    "search_knowledge": {},
    "lookup_user": {},
    "get_ticket": {},
    "list_user_tickets": {},
    "get_asset": {},
    "create_ticket": {},
}

for tool_name, arguments in required_argument_tests.items():
    try:
        execute_tool(tool_name, arguments)

    except ValueError as error:
        assert "Missing required tool arguments" in str(error)

    else:
        raise AssertionError(
            f"{tool_name} accepted missing required arguments!"
        )

print("PASS: Missing required arguments were rejected for all tools.")


# TEST 10: Invalid argument types must be rejected

invalid_type_tests = [
    ("get_ticket", {"ticket_id": 12345}),
    ("lookup_user", {"email": 12345}),
    ("search_knowledge", {"query": "password", "top_k": "3"}),
    ("list_user_tickets", {
        "email": "test@nawagroup.com",
        "limit": True,
    }),
    ("create_ticket", {
        "requester": "test@nawagroup.com",
        "subject": "Test",
        "category": "software",
        "priority": "P3",
        "description": 12345,
    }),
]

for tool_name, arguments in invalid_type_tests:
    try:
        execute_tool(tool_name, arguments)

    except ValueError as error:
        assert "Invalid type for argument" in str(error)

    else:
        raise AssertionError(
            f"{tool_name} accepted an invalid argument type!"
        )

print("PASS: Invalid argument types were rejected.")


# TEST 11: Empty strings must be rejected

empty_argument_tests = [
    ("search_knowledge", {"query": ""}),
    ("lookup_user", {"email": "   "}),
    ("get_ticket", {"ticket_id": ""}),
    ("list_user_tickets", {"email": "   "}),
    ("get_asset", {"email": ""}),
    ("create_ticket", {
        "requester": "test@nawagroup.com",
        "subject": "   ",
        "category": "software",
        "priority": "P3",
    }),
]

for tool_name, arguments in empty_argument_tests:
    try:
        execute_tool(tool_name, arguments)

    except ValueError as error:
        assert "cannot be empty" in str(error)

    else:
        raise AssertionError(
            f"{tool_name} accepted an empty string!"
        )

print("PASS: Empty string arguments were rejected.")

print("\n" + "=" * 50)
print("ALL 11 TOOL EXECUTION TEST GROUPS PASSED!")
print("=" * 50)
