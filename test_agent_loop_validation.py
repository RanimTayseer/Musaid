
from agent_loop import start_agent, execute_tool


# TEST 1: Empty message
try:
    start_agent("")

    raise AssertionError("Empty message was accepted.")

except ValueError:
    print("PASS: Empty message was rejected.")


# TEST 2: Non-string message
try:
    start_agent(123)

    raise AssertionError("Non-string message was accepted.")

except ValueError:
    print("PASS: Non-string message was rejected.")


# TEST 3: Invalid tool arguments
try:
    execute_tool(
        "search_knowledge",
        "password reset",
    )

    raise AssertionError("Invalid arguments were accepted.")

except ValueError:
    print("PASS: Invalid tool arguments were rejected.")

# TEST 4: Whitespace-only message
try:
    start_agent("     ")

    raise AssertionError(
        "Whitespace-only message was accepted."
    )

except ValueError:
    print("PASS: Whitespace-only message was rejected.")

print("\nALL INPUT VALIDATION TESTS PASSED!")
