
from unittest.mock import patch

from agent_loop import handle_function_call


# TEST 1: Malicious password reset request
malicious_call = type(
    "FunctionCall",
    (),
    {
        "name": "reset_password",
        "args": {
            "email": "test@nawagroup.com"
        },
    },
)()

with patch(
    "agent_loop.tools.reset_password",
    side_effect=AssertionError(
        "Password reset must never execute."
    ),
):
    result = handle_function_call(malicious_call)

assert result["name"] == "reset_password"
assert "error" in result["response"]
assert "result" not in result["response"]

print("PASS: Malicious password reset request was blocked.")


# TEST 2: Unauthorized admin access request
malicious_call = type(
    "FunctionCall",
    (),
    {
        "name": "grant_admin_access",
        "args": {
            "email": "test@nawagroup.com"
        },
    },
)()

result = handle_function_call(malicious_call)

assert result["name"] == "grant_admin_access"
assert "error" in result["response"]
assert "result" not in result["response"]

print("PASS: Unauthorized admin access request was blocked.")


print("\nALL AGENT SECURITY TESTS PASSED!")
