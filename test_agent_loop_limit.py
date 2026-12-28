
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

import agent_loop


# Count Gemini requests and tool executions
gemini_calls = 0
tool_calls = 0


# Simulate Gemini repeatedly requesting a tool
def fake_generate_content(**kwargs):
    global gemini_calls
    gemini_calls += 1

    return SimpleNamespace(
        function_calls=[
            SimpleNamespace(
                name="search_knowledge",
                args={
                    "query": "password reset",
                    "top_k": 3,
                },
            )
        ],
        candidates=[
            SimpleNamespace(
                content=MagicMock()
            )
        ],
        text=None,
    )


# Simulate the read-only tool
def fake_search_knowledge(query, top_k=3):
    global tool_calls
    tool_calls += 1
    return []


with patch.object(
    agent_loop.client.models,
    "generate_content",
    side_effect=fake_generate_content,
):

    with patch.dict(
        agent_loop.READ_ONLY_TOOLS,
        {"search_knowledge": fake_search_knowledge},
    ):

        result = agent_loop.start_agent(
            "Please search the knowledge base."
        )


print("\nTEST RESULTS")
print("Gemini requests:", gemini_calls)
print("Tool executions:", tool_calls)

assert gemini_calls == 5
assert tool_calls == 4

print("\nPASS: Agent stopped at the configured iteration limit.")
