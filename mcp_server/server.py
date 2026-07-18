"""MCP server: exposes the chat backend as one callable tool. Anything that
speaks MCP (our Slack bot, or Claude Desktop, or any other MCP client) can
call this tool without knowing anything about ChromaDB, BM25, or Gemini."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP
from extraction.gemini_client import get_client
from retrieval.ingest import build_retriever
from chat.core import answer_question
from gmail.auth import get_gmail_service
from gmail.reader import list_recent_emails
from gmail.extractor import extract_email_summary

mcp = FastMCP("invoice-rag")

_client = get_client()
_retriever = build_retriever(_client)


@mcp.tool()
def ask_invoice_question(session_id: str, question: str) -> str:
    """Answer a question about the indexed invoices, using hybrid retrieval
    (dense + sparse search) over the invoice data plus conversation memory
    for the given session_id."""
    answer, sources = answer_question(_client, _retriever, session_id, question)
    return answer


@mcp.tool()
def summarize_recent_emails(max_results: int = 3) -> str:
    """Fetches the user's most recent Gmail messages (read-only) and returns
    a structured summary (sender org, email type, key facts, action needed)
    for each one."""
    service = get_gmail_service()
    emails = list_recent_emails(service, max_results=max_results)
    summaries = []
    for e in emails:
        summary = extract_email_summary(e["body"], _client)
        summaries.append(f"Subject: {e['subject']}\n{summary.model_dump_json(indent=2)}")
    return "\n\n".join(summaries)


if __name__ == "__main__":
    mcp.run(transport="stdio")
