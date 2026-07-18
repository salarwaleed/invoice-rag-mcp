from google import genai
from google.genai import types
from extraction.gemini_client import retry_on_overload
from .schema import EmailSummary


@retry_on_overload
def extract_email_summary(email_body: str, client: genai.Client) -> EmailSummary:
    """Same schema-guided extraction technique as the invoice pipeline
    (Phase 1), applied to a different domain -- proves the pattern
    generalizes rather than being invoice-specific."""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Extract a structured summary from this email body:\n\n{email_body}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=EmailSummary,
        ),
    )
    return response.parsed
