"""The actual answer-a-question logic, shared by every interface (FastAPI
/chat, /chat/stream, and the MCP server for Slack) so there's exactly one
place that knows how to: check memory, rewrite the query, retrieve, and
generate."""
from google import genai
from extraction.gemini_client import retry_on_overload
from retrieval.hybrid import HybridRetriever
from . import memory


@retry_on_overload
def call_gemini(client: genai.Client, prompt: str) -> str:
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def rewrite_query(client: genai.Client, history: list[dict], message: str) -> str:
    """Turns a context-dependent question ("that invoice") into a standalone
    one ("INV-70481") before it goes to retrieval -- retrieval only ever sees
    the current message otherwise, with no idea what earlier turns discussed."""
    if not history:
        return message
    history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    prompt = f"""Conversation so far:
{history_text}

Latest question: {message}

Rewrite the latest question as a standalone question, replacing vague references
(like "that invoice" or "it") with the specific name/number/detail from the
conversation above. Return only the rewritten question, nothing else."""
    return call_gemini(client, prompt)


def build_prompt(history: list[dict], context: str, question: str) -> str:
    history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history) or "(no prior messages)"
    return f"""Conversation so far:
{history_text}

Relevant data retrieved for this question:
{context}

New question: {question}

Answer using only the relevant data and the conversation above. If the answer isn't in the data, say so clearly."""


def answer_question(
    client: genai.Client, retriever: HybridRetriever, session_id: str, message: str
) -> tuple[str, list[str]]:
    history = memory.get_history(session_id)
    search_query = rewrite_query(client, history, message)
    retrieved = retriever.search(search_query, n=3)
    context = "\n".join(r["text"] for r in retrieved)

    prompt = build_prompt(history, context, message)
    answer = call_gemini(client, prompt)

    memory.append_message(session_id, "user", message)
    memory.append_message(session_id, "assistant", answer)

    return answer, [r["id"] for r in retrieved]
