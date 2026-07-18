import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extraction.gemini_client import get_client
from gmail.auth import get_gmail_service
from gmail.reader import list_recent_emails
from gmail.extractor import extract_email_summary

client = get_client()
service = get_gmail_service()
emails = list_recent_emails(service, max_results=3)

for e in emails:
    summary = extract_email_summary(e["body"], client)
    print(f"\n=== {e['subject']} ===")
    print(summary.model_dump_json(indent=2))
