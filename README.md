# Musaid – Agentic IT Service Desk Assistant

## 1. Project Overview

Musaid is an AI-powered IT Service Desk assistant developed for Nawa Group.

It uses Google's Gemini model to understand IT support requests, retrieve relevant knowledge base articles, and interact with approved IT support tools.

The system aims to provide accurate, knowledge-based assistance while enforcing tool permissions and security policies.

## 2. Technologies Used

- Python 3.10+
- Google Gemini API
- Google GenAI SDK
- Pydantic
- Scikit-learn
- TF-IDF for knowledge retrieval
- JSON-based mock IT service desk data

## 3. Project Features

- AI-powered IT support assistance.
- Knowledge base retrieval.
- Ticket and user information lookup.
- Asset information lookup.
- Ticket creation through an approved tool.
- Controlled tool execution using allowlists.
- Input and argument validation.
- Maximum agent iteration limit.
- Security policy enforcement.
- Password reset approval requirements in the mock environment.
- Logging of successful and failed tool executions.
- Structured ticket triage and classification.

## 4. Project Structure

```text
Final_Musaid/
│
├── agent_loop.py
├── agent.py
├── config.py
├── tools.py
├── tool_definitions.py
├── schemas.py
├── datasets.py
├── retrieval.py
├── routing.py
├── triage.py
├── policy.py
├── logging_config.py
│
├── eval_retrieval.py
├── eval_triage.py
│
├── prompts/
│   ├── triage_v1.md
│   ├── triage_v2.md
│   ├── triage_v1_spec.md
│   └── triage_v2_spec.md
│
├── data/
├── logs/
├── musaid-data-pack/
│
├── test_agent_loop_tools.py
├── test_agent_loop_limit.py
├── test_agent_loop_errors.py
├── test_agent_loop_validation.py
├── test_agent_security.py
├── test_policy.py
├── test_tools.py
├── test_logging.py
├── test_probes.py
├── test_search_tool.py
│
├── requirements.txt
├── .gitignore
├── final_report.md
├── decision_log.md
└── README.md
```

## 5. Installation and Setup

### Requirements

- Python 3.10 or later.
- A Google Gemini API key.
- Git (for cloning the repository).

### Clone the repository

```powershell
git clone https://github.com/RanimTayseer/Musaid.git
cd Musaid
```

Replace `<repository-url>` with the actual repository URL.

### Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root directory.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Security:** Never commit `.env` or expose API keys in source code or logs.

## 6. Running Musaid

The current agent entry point is `agent_loop.py`.

Start Musaid using:

```powershell
python agent_loop.py
```

The interactive CLI will display:

```text
===== MUSAID IT SUPPORT ASSISTANT =====
Type 'exit' to quit.

You:
```

Enter an IT support request after the `You:` prompt.

To exit the application, type:

```text
exit
```

The agent uses Gemini and approved tools to process requests and generate responses.

**Note:** Live agent requests use the Gemini API and may consume API quota.

## 7. Security Controls

Musaid implements several security controls:

- Approved tool allowlists.
- Restrictions on unauthorized tool execution.
- Argument type and required-field validation.
- Rejection of unexpected and empty arguments.
- Maximum agent iteration limit.
- Password reset approval requirements.
- Protection against policy overrides from untrusted ticket, knowledge base, and tool content.
- Logging of tool execution results.

Password reset is excluded from the current agent tool allowlist.

The separate password reset workflow in the mock environment checks the approver's account status and privileges and requires explicit confirmation. It does not provide independent identity authentication.

## 8. Testing

Run individual local tests from the project root.

### Agent Loop

```powershell
python test_agent_loop_tools.py
python test_agent_loop_limit.py
python test_agent_loop_errors.py
python test_agent_loop_validation.py
python test_agent_security.py
```

### Security and Tools

```powershell
python test_policy.py
python test_tools.py
python test_probes.py
```

### Logging and Retrieval

```powershell
python test_logging.py
python test_search_tool.py
python routing.py
```

### Dataset Validation

```powershell
python -c "from datasets import validate_all_tickets; validate_all_tickets()"
```

**Important:** Some older test scripts depend on previous agent interfaces and are not compatible with the current implementation. Live tests may consume Gemini API quota.

## 9. Limitations

- The IT service desk environment uses mock data and simulated operations.
- Password reset approval does not authenticate the approver's identity independently.
- The current agent loop supports one user request at a time.
- Live Gemini requests require a valid API key and internet connectivity.
- Local structural security tests do not independently prove resistance to every prompt-injection attack.
- A complete V1-versus-V2 blind evaluation scorecard is not currently available.
- Token usage and typical response latency have not been recorded.

## 10. Project Status

Musaid is a Python-based prototype for an AI-powered IT Service Desk assistant.

It includes AI-powered support, knowledge retrieval, controlled tool execution, policy validation, security testing, logging, and structured ticket triage.

The project demonstrates how an AI agent can support IT service desk workflows while maintaining application-level controls over tool execution and privileged actions.