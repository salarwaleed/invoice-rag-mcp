"""Turns any of the three input types into plain text. No schema/JSON here yet —
that's a separate, shared step in gemini_client.extract_structured()."""
import fitz  # PyMuPDF
from pathlib import Path
from google import genai
from PIL import Image
from .gemini_client import retry_on_overload


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_digital_pdf(path: Path) -> str:
    doc = fitz.open(path)
    return "\n".join(page.get_text() for page in doc)


@retry_on_overload
def read_scanned_image(path: Path, client: genai.Client) -> str:
    image = Image.open(path)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=["Transcribe all the text visible in this image, exactly as written. Return only the transcribed text, nothing else.", image],
    )
    return response.text


def get_plain_text(path: Path, client: genai.Client) -> str:
    """Routes a file to the right reader based on its extension. This is the
    'source -> tool -> plain text' fork we diagrammed for Phase 1."""
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return read_text_file(path)
    if suffix == ".pdf":
        return read_digital_pdf(path)
    if suffix in (".png", ".jpg", ".jpeg"):
        return read_scanned_image(path, client)
    raise ValueError(f"Unsupported file type: {suffix}")
