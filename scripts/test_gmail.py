import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gmail.auth import get_gmail_service
from gmail.reader import list_recent_emails

service = get_gmail_service()
emails = list_recent_emails(service, max_results=3)

for e in emails:
    print(f"\n=== {e['subject']} ===")
    print(f"From: {e['sender']}")
    print(f"Date: {e['date']}")
    print(f"Body preview: {e['body'][:200]!r}")
