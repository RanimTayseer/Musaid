# Musaid: Decision Log

This document records the main technical and design decisions made during the Musaid project.

## D-01: Python command-line interface

**Decision:** Build Musaid as an interactive Python CLI.

**Reason:** The project focuses on agent behavior, tool use, safety, and evaluation rather than frontend development.

**Trade-off:** The system is not accessible through a web or mobile interface.

## D-02: Google Gemini as the language model

**Decision:** Use Google Gemini through the official `google-genai` Python SDK.

**Reason:** It supports structured generation and function calling required by the agent workflow.

**Trade-off:** The application requires an API key and is subject to API availability and usage limits.

## D-03: Pydantic for structured validation

**Decision:** Use Pydantic models to validate triage results and ticket data.

**Reason:** Structured validation prevents missing fields, invalid enum values, unexpected fields, and inconsistent priority assignments.

**Trade-off:** Prompt outputs must follow the defined schema exactly.

## D-04: Separate policy from prompts

**Decision:** Store security and action restrictions in `policy.json` and enforce them through Python code.

**Reason:** Safety rules must not depend only on model instructions.

**Trade-off:** Policy changes may require corresponding code and test updates.

## D-05: Knowledge retrieval using TF-IDF

**Decision:** Use TF-IDF and cosine similarity for knowledge-base retrieval.

**Reason:** It provides a lightweight, understandable retrieval approach without requiring a vector database or external infrastructure.

**Trade-off:** Semantic matching may be weaker for complex wording and multilingual queries.

## D-06: Limit retrieval results

**Decision:** Return up to three knowledge results using `top_k=3`.

**Reason:** A small result set helps the agent focus on relevant articles and reduces unnecessary context.

**Trade-off:** Relevant information may be missed if it is not among the top three results.

## D-07: Keep two triage prompt versions

**Decision:** Retain `triage_v1.md` and `triage_v2.md`, with V2 used by the current application.

**Reason:** V2 includes more detailed classification, subcategory, and security instructions.

**Trade-off:** The current evaluation script does not automatically compare both versions.

## D-08: Restrict privileged actions

**Decision:** Use an explicit tool allowlist in the agent loop and block password resets through the normal execution path.

**Reason:** The language model must not independently authorize sensitive operations.

**Trade-off:** Privileged actions require a separate controlled approval process.

## D-09: Use a mock IT service desk

**Decision:** Use simulated users, tickets, assets, and service desk operations.

**Reason:** This allows safe testing without accessing real organizational systems or personal data.

**Trade-off:** Results do not demonstrate integration with a production ITSM platform.

## D-10: Limit agent iterations

**Decision:** Set the maximum agent loop to five iterations.

**Reason:** This prevents uncontrolled tool-calling loops and limits unnecessary model requests.

**Trade-off:** Some complex requests may require human handoff when the iteration limit is reached.

## D-11: Maintain logs

**Decision:** Record agent activity and tool execution outcomes in application logs.

**Reason:** Logs support troubleshooting, auditing, and reconstruction of system behavior.

**Trade-off:** Logs must be reviewed to ensure they do not expose sensitive information.

## D-12: Validate security controls through tests

**Decision:** Use policy, tool, agent-loop, and security tests to verify important restrictions.

**Reason:** Safety controls should be tested independently of the model's generated responses.

**Trade-off:** Passing the existing tests does not prove resistance to every possible prompt injection or production security threat.

---

## Overall design principle

Musaid follows a controlled agent design: the model interprets requests and proposes tool calls, while application code validates inputs, enforces policy, restricts actions, and records execution outcomes.