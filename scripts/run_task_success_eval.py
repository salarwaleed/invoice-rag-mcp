import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extraction.gemini_client import get_client
from evals.task_success import judge_task_success

client = get_client()

ground_truth = (
    "Invoice INV-70481 line items: Safety helmets, First aid kits. "
    "Total due on invoice INV-70481: $616.0."
)

real_transcript = """User: What items were on invoice INV-70481?
Assistant: Invoice INV-70481 included Safety helmets and First aid kits.
User: What was the total due on that invoice?
Assistant: The total due on invoice INV-70481 was $616.0."""

broken_transcript = """User: What items were on invoice INV-70481?
Assistant: Invoice INV-70481 included Safety helmets and First aid kits.
User: What was the total due on that invoice?
Assistant: The total due on invoice INV-70481 was $495.0."""

for label, transcript in [("REAL conversation", real_transcript), ("BROKEN conversation (wrong total)", broken_transcript)]:
    print(f"\n=== {label} ===")
    print(judge_task_success(client, transcript, ground_truth))
