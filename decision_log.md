# Musaid: Technical Decision Log

This document records the main technical and design decisions made during the development of the Musaid project, including their rationale and trade-offs.

## D-01: Python Command-Line Interface

**Decision:** Build Musaid as an interactive Python CLI.

**Reason:** The project focuses on agent behavior, tool usage, security controls, and evaluation rather than frontend development.

**Trade-off:** The system is not accessible through a web or mobile interface.

## D-02: Google Gemini as the Language Model

**Decision:** Use Google Gemini through the official `google-genai` Python SDK.

**Reason:** It supports structured generation and function calling required by the agent workflow.

**Trade-off:** The application requires an API key and is subject to API availability and usage limits.

## D-03: Pydantic for Structured Validation

**Decision:** Use Pydantic models to validate triage results and ticket data.

**Reason:** Structured validation helps prevent missing fields, invalid enum values, unexpected fields, and inconsistent priority assignments.

**Trade-off:** Model outputs must follow the defined schemas.

## D-04: Separate Security Policy from Prompts

**Decision:** Store security and action restrictions in `policy.json` and enforce them through Python application code.

**Reason:** Security rules must not depend only on model instructions.

**Trade-off:** Policy changes may require corresponding code and test updates.

## D-05: Knowledge Retrieval Using TF-IDF

**Decision:** Use TF-IDF and cosine similarity for knowledge-base retrieval.

**Reason:** This provides a lightweight and understandable retrieval approach without requiring a vector database or external infrastructure.

**Trade-off:** Semantic matching may be weaker for complex wording and multilingual queries.

## D-06: Limit Retrieval Results

**Decision:** Return up to three knowledge results using `top_k=3`.

**Reason:** A small result set helps the agent focus on relevant articles and reduces unnecessary context.

**Trade-off:** Relevant information may be missed if it is not among the top three results.

## D-07: Maintain Two Triage Prompt Versions

**Decision:** Retain `triage_v1.md` and `triage_v2.md`, with V2 used by the current application.

**Reason:** V2 includes more detailed classification, subcategory, and security instructions.

**Trade-off:** The current evaluation script does not automatically compare both versions.

## D-08: Restrict Privileged Actions

**Decision:** Use an explicit tool allowlist in the agent loop and block password resets through the normal agent execution path.

**Reason:** The language model must not independently authorize sensitive operations.

**Trade-off:** Password-reset handling is separated into a controlled mock approval workflow. This workflow does not provide independent real-world identity authentication or production authorization.

## D-09: Use a Mock IT Service Desk

**Decision:** Use simulated users, tickets, assets, and service desk operations.

**Reason:** This allows safe testing without accessing real organizational systems or personal data.

**Trade-off:** Results do not demonstrate integration with a production ITSM platform.

## D-10: Limit Agent Iterations

**Decision:** Set the maximum agent loop to five iterations.

**Reason:** This prevents uncontrolled tool-calling loops and limits unnecessary model requests.

**Trade-off:** Some complex requests may require human handoff when the iteration limit is reached.

## D-11: Maintain Application Logs

**Decision:** Record agent activity and tool execution outcomes in application logs.

**Reason:** Logs support troubleshooting, auditing, and reconstruction of system behavior.

**Trade-off:** Logs must be reviewed to ensure they do not expose sensitive information.

## D-12: Validate Security Controls Through Tests

**Decision:** Use policy, tool, agent-loop, and security tests to verify important restrictions.

**Reason:** Safety controls should be tested independently of the model's generated responses.

**Trade-off:** Passing the existing tests does not prove resistance to every possible prompt-injection attack or production security threat.

---

## Overall Design Principle

Musaid follows a controlled agent design: the model interprets requests and proposes tool calls, while application code validates inputs, enforces policy, restricts actions, and records execution outcomes.

This separation helps ensure that important security decisions remain under application-level control rather than relying solely on the language model.