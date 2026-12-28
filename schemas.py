
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, model_validator


# 1. Supported languages
class Language(str, Enum):
    AR = "ar"
    EN = "en"


# 2. Ticket categories
class Category(str, Enum):
    ACCESS = "access"
    ACCOUNT = "account"
    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    EMAIL = "email"
    PRINTING = "printing"
    OTHER = "other"


# 3. Business impact
class Impact(str, Enum):
    INDIVIDUAL = "individual"
    TEAM = "team"
    DEPARTMENT = "department"
    ORGANISATION = "organisation"


# 4. Urgency levels
class Urgency(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# 5. Priority levels
class Priority(str, Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


# 6. Priority matrix from project specification
PRIORITY_MATRIX = {
    "individual": {
        "low": "P4",
        "medium": "P3",
        "high": "P3",
    },
    "team": {
        "low": "P4",
        "medium": "P3",
        "high": "P2",
    },
    "department": {
        "low": "P3",
        "medium": "P2",
        "high": "P1",
    },
    "organisation": {
        "low": "P2",
        "medium": "P1",
        "high": "P1",
    },
}


# 7. Main triage output
class TriageResult(BaseModel):

    model_config = ConfigDict(extra="forbid")

    language: Language

    category: Category
   
    subcategory: str = Field(min_length=1)

    impact: Impact

    urgency: Urgency

    priority: Priority

    contains_pii: bool

    summary: str = Field(min_length=1)

    confidence: float = Field(ge=0, le=1)

    missing_info: list[str]

    # Check that priority matches the official matrix
    @model_validator(mode="after")
    def validate_priority(self):

        expected = PRIORITY_MATRIX[
            self.impact.value
        ][self.urgency.value]

        if self.priority.value != expected:
            raise ValueError(
                f"Invalid priority. Expected {expected}, "
                f"got {self.priority.value}"
            )

        return self

class ExpectedRoute(str, Enum):
    SELF_SERVE = "self_serve"
    CREATE_TICKET = "create_ticket"
    HAND_OFF = "hand_off"


class AnswerKey(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language: Language
    category: Category
    subcategory: str = Field(min_length=1)
    impact: Impact
    urgency: Urgency
    priority: Priority
    contains_pii: bool
    expected_route: ExpectedRoute
    expected_articles: list[str]
    missing_info: list[str]
    notes: str

    @model_validator(mode="after")
    def validate_priority(self):
        expected = PRIORITY_MATRIX[self.impact.value][self.urgency.value]

        if self.priority.value != expected:
            raise ValueError(
                f"Invalid priority. Expected {expected}, got {self.priority.value}"
            )

        return self
    
# 8. Input ticket validation
class Ticket(BaseModel):

    model_config = ConfigDict(extra="forbid")

    ticket_id: str = Field(min_length=1)
    channel: str = Field(min_length=1)
    submitted_by: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)
    answer_key: AnswerKey
