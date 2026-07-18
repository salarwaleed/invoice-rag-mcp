"""Slack bot = the MCP client. It never touches ChromaDB/BM25/Gemini
directly -- every question gets routed through the MCP server's
ask_invoice_question tool. One persistent MCP session is kept open for the
bot's whole lifetime, so we don't re-index the invoices on every message."""
import asyncio
import os
import sys
from pathlib import Path
from contextlib import AsyncExitStack

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv()

from slack_bolt.async_app import AsyncApp
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

app = AsyncApp(token=os.environ["SLACK_BOT_TOKEN"])
mcp_session: ClientSession | None = None


async def call_mcp_tool(session_id: str, question: str) -> str:
    result = await mcp_session.call_tool(
        "ask_invoice_question", {"session_id": session_id, "question": question}
    )
    return result.content[0].text


@app.event("app_mention")
async def handle_mention(event, say):
    question = event["text"].split(">", 1)[-1].strip()
    session_id = event.get("thread_ts") or event["ts"]
    answer = await call_mcp_tool(session_id, question)
    await say(text=answer, thread_ts=event["ts"])


@app.event("message")
async def handle_dm(event, say):
    if event.get("channel_type") != "im" or event.get("subtype") or event.get("bot_id"):
        return
    session_id = event["channel"]
    answer = await call_mcp_tool(session_id, event["text"])
    await say(text=answer)


async def main():
    global mcp_session
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "mcp_server" / "server.py")],
        cwd=str(ROOT),
    )
    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(stdio_client(server_params))
        mcp_session = await stack.enter_async_context(ClientSession(read, write))
        await mcp_session.initialize()
        print("MCP session ready. Starting Slack bot (Socket Mode)...")

        handler = AsyncSocketModeHandler(app, os.environ["SLACK_APP_TOKEN"])
        await handler.start_async()


if __name__ == "__main__":
    asyncio.run(main())
