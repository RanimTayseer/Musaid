
import json
import time
from pathlib import Path

from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError
from pydantic import ValidationError

from config import GEMINI_API_KEY, GEMINI_MODEL
from schemas import TriageResult


BASE_DIR = Path(__file__).resolve().parent
PROMPT_FILE = BASE_DIR / "prompts" / "triage_v2.md"

client = genai.Client(api_key=GEMINI_API_KEY)


def load_prompt():
    if not PROMPT_FILE.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {PROMPT_FILE}"
        )

    return PROMPT_FILE.read_text(encoding="utf-8")


def generate_with_retry(instructions, ticket_input):
    max_attempts = 4
    retryable_codes = [429, 500, 502, 503, 504]

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=json.dumps(ticket_input, ensure_ascii=False),
                config=types.GenerateContentConfig(
                    system_instruction=instructions,
                    response_mime_type="application/json",
                    response_json_schema=TriageResult.model_json_schema(),
                    temperature=0,
                ),
            )

            return response

        except (ServerError, ClientError) as error:
            status_code = getattr(error, "code", None)

            if status_code not in retryable_codes:
                raise

            if attempt == max_attempts - 1:
                raise

            wait_seconds = 6 * (2 ** attempt)

            print(
                f"Temporary Gemini error ({status_code}). "
                f"Retrying in {wait_seconds} seconds..."
            )

            time.sleep(wait_seconds)

    raise RuntimeError("Gemini request failed after all retry attempts.")


def triage_ticket(ticket):
    instructions = load_prompt()

    ticket_input = {
        "ticket_id": ticket["ticket_id"],
        "channel": ticket["channel"],
        "subject": ticket["subject"],
        "body": ticket["body"],
    }

    response = generate_with_retry(instructions, ticket_input)

    if not response.text:
        raise RuntimeError(
            f"No text response returned for {ticket['ticket_id']}"
        )

    try:
        result = TriageResult.model_validate_json(response.text)

    except ValidationError as exc:
        raise RuntimeError(
            f"Invalid triage response for {ticket['ticket_id']}: {exc}"
        ) from exc

    return result
