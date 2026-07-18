from extraction.gemini_client import retry_on_overload
from google import genai


@retry_on_overload
def judge_task_success(client: genai.Client, transcript: str, ground_truth: str) -> str:
    """LLM-as-judge: no exact-match answer key for a whole conversation, so a
    separate Gemini call reviews the transcript against a stated ground truth
    and judges pass/fail, the way a human reviewer would."""
    prompt = f"""You are grading a conversation between a user and a Q&A assistant.

Conversation transcript:
{transcript}

Ground truth facts the assistant should have gotten right:
{ground_truth}

Did the assistant's answers correctly and completely reflect the ground truth,
across the whole conversation? Reply with PASS or FAIL on the first line, then
a one-sentence reason."""
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
