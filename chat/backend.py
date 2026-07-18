from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from extraction.gemini_client import get_client, retry_on_overload
from retrieval.ingest import build_retriever
from . import memory
from .core import rewrite_query, build_prompt, answer_question

app = FastAPI()

client = get_client()
retriever = build_retriever(client)


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    answer, sources = answer_question(client, retriever, req.session_id, req.message)
    return ChatResponse(answer=answer, sources=sources)


@retry_on_overload
def open_stream(prompt: str):
    return client.models.generate_content_stream(model="gemini-2.5-flash", contents=prompt)


@app.post("/chat/stream")
def chat_stream(req: ChatRequest) -> StreamingResponse:
    history = memory.get_history(req.session_id)
    search_query = rewrite_query(client, history, req.message)
    retrieved = retriever.search(search_query, n=3)
    context = "\n".join(r["text"] for r in retrieved)
    prompt = build_prompt(history, context, req.message)

    def generate():
        full_answer = ""
        for chunk in open_stream(prompt):
            if chunk.text:
                full_answer += chunk.text
                yield chunk.text
        memory.append_message(req.session_id, "user", req.message)
        memory.append_message(req.session_id, "assistant", full_answer)

    return StreamingResponse(generate(), media_type="text/plain")
