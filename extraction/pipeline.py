from pathlib import Path
from .gemini_client import get_client, extract_structured
from .readers import get_plain_text
from .schema import Invoice


def extract(file_path: str | Path) -> Invoice:
    path = Path(file_path)
    client = get_client()
    text = get_plain_text(path, client)
    return extract_structured(text, client)
