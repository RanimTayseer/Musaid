
from logging_config import logger, LOG_FILE
from agent_loop import handle_function_call


# TEST 1: Log a test message
logger.info("Logging test started.")

# TEST 2: Simulate a successful tool call
from unittest.mock import patch

with patch.dict(
    "agent_loop.READ_ONLY_TOOLS",
    {
        "get_ticket": lambda ticket_id: {
            "ticket_id": ticket_id,
            "status": "closed"
        }
    },
):
    result = handle_function_call(
        type(
            "FunctionCall",
            (),
            {
                "name": "get_ticket",
                "args": {"ticket_id": "TEST-LOG-001"},
            },
        )()
    )

assert "result" in result["response"]

# TEST 3: Verify log file
assert LOG_FILE.exists(), "Log file was not created."

log_content = LOG_FILE.read_text(encoding="utf-8")

assert "Logging test started." in log_content
assert "Tool requested: get_ticket" in log_content
assert "Tool execution successful: get_ticket" in log_content

print("PASS: Logging test message recorded.")
print("PASS: Successful tool execution recorded.")
print("PASS: Log file verified.")
print("\nALL LOGGING TESTS PASSED!")

# TEST 4: Simulate a failed tool call

with patch.dict(
    "agent_loop.READ_ONLY_TOOLS",
    {
        "get_ticket": lambda ticket_id: (
            _ for _ in ()
        ).throw(ValueError("Simulated test error"))
    },
):
    result = handle_function_call(
        type(
            "FunctionCall",
            (),
            {
                "name": "get_ticket",
                "args": {"ticket_id": "TEST-LOG-ERROR"},
            },
        )()
    )

assert "error" in result["response"]

log_content = LOG_FILE.read_text(encoding="utf-8")

assert "Tool execution failed: get_ticket" in log_content
assert "ValueError" in log_content

print("PASS: Failed tool execution recorded.")