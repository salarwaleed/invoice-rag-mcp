import base64
import re
import html


def _get_header(headers: list[dict], name: str) -> str:
    for h in headers:
        if h["name"].lower() == name.lower():
            return h["value"]
    return ""


def _strip_html(raw_html: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _find_part(payload: dict, mime_type: str) -> str:
    if payload.get("mimeType") == mime_type and "data" in payload.get("body", {}):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    for part in payload.get("parts", []):
        found = _find_part(part, mime_type)
        if found:
            return found
    return ""


def _extract_plain_text(payload: dict) -> str:
    """Emails are often multipart (plain text + HTML versions). Prefer the
    real text/plain body; many bank/insurance notification emails skip
    plain-text entirely and only send HTML, so fall back to stripping tags
    from text/html rather than silently returning empty."""
    plain = _find_part(payload, "text/plain")
    if plain:
        return plain
    return _strip_html(_find_part(payload, "text/html"))


def list_recent_emails(service, max_results: int = 5, query: str = "") -> list[dict]:
    """Returns [{id, subject, sender, date, body}, ...] for the most recent
    matching emails. query uses Gmail's normal search syntax (e.g. 'from:x')."""
    response = service.users().messages().list(userId="me", maxResults=max_results, q=query).execute()
    message_ids = [m["id"] for m in response.get("messages", [])]

    emails = []
    for msg_id in message_ids:
        msg = service.users().messages().get(userId="me", id=msg_id, format="full").execute()
        headers = msg["payload"].get("headers", [])
        emails.append({
            "id": msg_id,
            "subject": _get_header(headers, "Subject"),
            "sender": _get_header(headers, "From"),
            "date": _get_header(headers, "Date"),
            "body": _extract_plain_text(msg["payload"]),
        })
    return emails
