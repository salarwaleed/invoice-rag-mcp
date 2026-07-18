from pydantic import BaseModel


class EmailSummary(BaseModel):
    sender_organization: str | None = None
    email_type: str | None = None  # e.g. "bank statement notification", "newsletter", "insurance statement"
    key_facts: list[str] = []
    action_required: str | None = None
