
from google.genai import types


# Read-only tools available to Gemini

function_declarations = [

    types.FunctionDeclaration(
        name="search_knowledge",
        description="Search the approved IT knowledge base for relevant articles.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "top_k": {"type": "integer"}
            },
            "required": ["query"]
        }
    ),

    types.FunctionDeclaration(
        name="lookup_user",
        description="Look up an employee using their email address.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "email": {"type": "string"}
            },
            "required": ["email"]
        }
    ),

    types.FunctionDeclaration(
        name="get_ticket",
        description="Retrieve an existing IT support ticket by its ID.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string"}
            },
            "required": ["ticket_id"]
        }
    ),

    types.FunctionDeclaration(
        name="list_user_tickets",
        description="List recent IT tickets belonging to an employee.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "email": {"type": "string"},
                "limit": {"type": "integer"}
            },
            "required": ["email"]
        }
    ),

    types.FunctionDeclaration(
        name="get_asset",
        description="Retrieve the IT asset assigned to an employee.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "email": {"type": "string"}
            },
            "required": ["email"]
        }
    ),
]


musaid_read_tools = types.Tool(
    function_declarations=function_declarations
)


# Only approved write tool available to Gemini

create_ticket_declaration = types.FunctionDeclaration(
    name="create_ticket",
    description=(
        "Create an IT support ticket when the issue "
        "requires human support."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "requester": {"type": "string"},
            "subject": {"type": "string"},
            "category": {"type": "string"},
            "priority": {"type": "string"},
            "description": {"type": "string"}
        },
        "required": [
            "requester",
            "subject",
            "category",
            "priority"
        ]
    }
)


musaid_create_ticket_tool = types.Tool(
    function_declarations=[
        create_ticket_declaration
    ]
)


# Tools available to Gemini

musaid_tools = [
    musaid_read_tools,
    musaid_create_ticket_tool,
]
