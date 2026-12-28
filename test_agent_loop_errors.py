
import sys
from pathlib import Path
from unittest.mock import patch

# Add the data pack directory to Python path
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
)

sys.path.insert(0, str(DATA_DIR))

import mock_desk

from agent_loop import handle_function_call


# TEST 1: NotFound error
mock_desk.force_error(
    "get_ticket",
    times=1,
    kind="not_found",
)

result = handle_function_call(
    type(
        "FunctionCall",
        (),
        {
            "name": "get_ticket",
            "args": {"ticket_id": "INC-9999"},
        },
    )()
)

assert "error" in result["response"]
assert "result" not in result["response"]

print("PASS: NotFound error was handled.")


# TEST 2: TransientFailure error
mock_desk.force_error(
    "get_ticket",
    times=1,
    kind="transient",
)

result = handle_function_call(
    type(
        "FunctionCall",
        (),
        {
            "name": "get_ticket",
            "args": {"ticket_id": "INC-3001"},
        },
    )()
)

assert "error" in result["response"]
assert "result" not in result["response"]

print("PASS: TransientFailure error was handled.")


# TEST 3: create_ticket failure
def fail_create_ticket(**kwargs):
    raise RuntimeError("Simulated ticket creation failure.")


with patch.dict(
    "agent_loop.WRITE_TOOLS",
    {"create_ticket": fail_create_ticket},
):
    result = handle_function_call(
        type(
            "FunctionCall",
            (),
            {
                "name": "create_ticket",
                "args": {
                    "requester": "reem.alsalem@nawagroup.com",
                    "subject": "Test ticket",
                    "category": "software",
                    "priority": "P3",
                    "description": "Testing error handling.",
                },
            },
        )()
    )

assert result["name"] == "create_ticket"
assert "error" in result["response"]
assert "result" not in result["response"]

print("PASS: create_ticket failure was handled correctly.")


print("\nALL ERROR HANDLING TESTS PASSED!")
