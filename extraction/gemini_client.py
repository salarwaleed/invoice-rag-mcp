import os
from google import genai
from google.genai import types
from google.genai import errors
from dotenv import load_dotenv
from tenacity import retry, retry_if_exception_type, wait_exponential, stop_after_attempt
from .schema import Invoice

load_dotenv()

retry_on_overload = retry(
    retry=retry_if_exception_type(errors.ServerError),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    stop=stop_after_attempt(8),
    reraise=True,
)


def get_client() -> genai.Client:
    api_key = os.environ["GEMINI_API_KEY"]
    return genai.Client(api_key=api_key)


@retry_on_overload
def extract_structured(text: str, client: genai.Client) -> Invoice:
    """The shared schema-guided extraction step: same function regardless of
    whether the plain text came from a .txt file, a PDF, or a scanned image."""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Extract the invoice fields from this document text:\n\n{text}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Invoice,
        ),
    )
    return response.parsed
