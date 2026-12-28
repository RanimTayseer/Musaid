# Musaid: Final Report

## What it does

Musaid is a Python command-line IT Service Desk assistant built using Google Gemini, structured outputs, Pydantic validation, and a mock IT service desk environment.

The delivered system can:
- Classify IT support requests by language, category, subcategory, impact, urgency, and priority.
- Search a knowledge base of 25 IT support articles and return up to three relevant results.
- Answer supported questions using retrieved knowledge rather than inventing troubleshooting instructions.
- Look up mock users, tickets, and assets.
- Create mock support tickets when appropriate.
- Route requests that require additional information or human assistance.
- Enforce action restrictions through code and a separate policy configuration.

The agent loop has a maximum of five iterations. The project runs as an interactive Python CLI and does not include a web interface, production database, or cloud deployment.

## Numbers

### Data validation
- 25 tickets were validated successfully.
- 20 open tickets and 5 blind tickets were included.
- Invalid tickets: 0.

### Triage evaluation
The recorded V2 evaluation after adding subcategory classification achieved:
- Overall field accuracy: 92.86% (130/140 comparisons).
- Subcategory accuracy: 50% (10/20).
- The other six evaluated fields achieved 100% accuracy (20/20 each).

After targeted corrections, a separate targeted evaluation passed 9/9 tickets (63/63 field comparisons).

A complete, independently documented V1-versus-V2 blind-split scorecard is not available. Therefore, these results should not be interpreted as a complete prompt-version comparison.

### Retrieval evaluation
- Evaluation questions: 15.
- Top-1 accuracy: 15/15 (100%).
- Hit@3: 15/15 (100%).
- Maximum returned results: 3 (`top_k=3`).

The chunk size used for this result was not recorded in the available evaluation evidence.

### Scenarios
Ten acceptance scenarios are defined in `scenarios.json`, covering grounded answers, conflicting knowledge articles, ticket creation, missing information, major outages, sensitive information, unsupported questions, and password-reset refusal.

The available evidence does not contain a complete final outcome record for all ten scenarios. Their definition is confirmed, but a full 10/10 execution result cannot be claimed.

### Runtime metrics
Token usage and elapsed time for a typical resolution were not captured in the available logs. These metrics remain unreported.

## What does not work

1. **Subcategory classification:** The initial V2 evaluation showed lower accuracy for subcategories. Targeted prompt corrections improved the selected test cases, but broader evaluation is still needed.

2. **Prompt comparison:** The current triage implementation loads V2 only. The evaluation script does not automatically compare V1 and V2 or save scorecards.

3. **Evaluation evidence:** The evaluation script prints results to the console but does not persist a complete scorecard. Scenario definitions are present, but a complete execution report is missing.

4. **Arabic test data:** Some Arabic questions in `retrieval_eval.json` contain text-encoding corruption. This reduces the quality of the evaluation data and should be corrected before future evaluation runs.

5. **Retrieval measurements:** Hit@3 is recorded, but chunk size, token usage, and typical response latency are not documented.

6. **Production readiness:** The service desk is simulated. User records, tickets, assets, and write operations are mock data and do not connect to a real ITSM platform.

7. **Security evaluation:** Eight injection probes are defined and their metadata is validated. A complete live execution of all eight probes has not been documented. Resistance to every injection scenario therefore remains a residual risk.

## The safety gate

The project separates action policy from model instructions through `policy.py` and `policy.json`.

The policy prevents the model from authorizing privileged actions and requires human approval for password resets.

The agent loop uses an explicit tool allowlist. `reset_password` and `add_worklog` are not permitted through the normal agent execution path. The password-reset mock flow has a separate confirmation gate that checks approval information and records the approver in its audit data.

Testing included:
- Policy validation tests: 9 passed.
- Tool tests: 22 test sections passed, including checks for missing approval, missing confirmation, and invalid approvers.
- Agent security tests confirmed that unauthorized privileged tool requests are blocked.

The application log also contains refused password-reset attempts. The recorded entries show `Tool requested: reset_password`, followed by `Tool execution failed: reset_password | Error type: PermissionError`.

This demonstrates that the normal agent path blocks the operation. It does not establish real-world identity verification or production authorization.

## What I would do differently

With another week, I would prioritize:

1. Build a reproducible V1-versus-V2 evaluation process that uses the same blind dataset and automatically saves field-level scorecards.
2. Complete and document all ten acceptance scenarios, including the two refusal cases.
3. Execute all eight security probes in a controlled test environment and document both successful blocks and residual risks.
4. Fix Arabic text encoding in the evaluation dataset and repeat retrieval evaluation.
5. Record token usage, latency, retrieval chunking configuration, and complete run logs.
6. Improve subcategory classification using failure analysis and a larger representative test set.
7. Integrate with a real ITSM platform only after the mock implementation, security controls, and evaluation evidence are sufficiently validated.

The main lesson is that a working agent is not enough: reliable evaluation, reproducible evidence, and enforceable safety controls are equally important.