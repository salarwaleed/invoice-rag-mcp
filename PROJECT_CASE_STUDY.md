# Case Study — Invoice RAG: structured extraction, hybrid retrieval, and evaluated agent tooling

### From scanned documents to a chat backend answering questions in Slack, with real evals instead of eyeballing

---

## Overview

| | |
|---|---|
| **Domain** | LLM application engineering · structured data extraction · hybrid retrieval-augmented generation (RAG) · agent evaluation · MCP protocol integration |
| **Core stack** | Python 3.13 · FastAPI · Google Gemini API · ChromaDB (dense retrieval) · rank_bm25 (sparse retrieval) · RAGAS · MCP (Model Context Protocol) · slack-bolt (Socket Mode) · Gmail API (OAuth2) · SQLite |
| **Scope** | A pipeline that extracts structured JSON from unstructured documents (plain text, digital PDFs, scanned images), indexes the result for hybrid search, answers natural-language questions through a memory-aware chat backend, is scored end-to-end with real retrieval/faithfulness/task-success metrics, and is exposed through both Slack and Gmail via a shared MCP server. |
| **Status** | **Shipped and verified end-to-end.** Every component was tested against real execution — real API calls, a real Slack workspace, a real Gmail inbox — not assumed to work from reading the code. |
| **Signature results** | Found and fixed a BM25 tokenization bug that was silently defeating exact-match search; caught a deliberately fabricated LLM answer with RAGAS, watching faithfulness drop from 1.00 to 0.00 while relevancy stayed unchanged; built genuine MCP client/server architecture wired into a live Slack bot and a live Gmail inbox. |

---

## 1. Problem and motivation

This project is a mentorship assignment from Ali Zia Khan, a follow-up to an earlier project he reviewed positively. The brief: build structured-data extraction from unstructured documents, connect it to hybrid retrieval (a technique not used before), wrap it in a chat backend, evaluate it properly (golden examples, retrieval metrics, RAGAS, agent-level evals — new emphasis this round), and expose it through Slack and Gmail via MCP. The goal is dual: strengthen a GitHub portfolio and prepare for a real upcoming interview.

The build followed a deliberate teach-back discipline throughout — every concept was explained before code was written, and verified back in plain language before moving on — so the result is not just working software but a system whose design decisions can actually be defended out loud.

---

## 2. System architecture

The system has five layers, each built and independently verified before the next was started:

```
Plain text / Digital PDF / Scanned photo
        │            │             │
     (read)     PyMuPDF        Gemini vision
        └────────────┴─────────────┘
                     │
              Schema-guided extraction (Gemini structured output)
                     │
              Chunk (per invoice section)
                     │
        ┌────────────┴─────────────┐
     ChromaDB                   BM25
   (dense/meaning)          (sparse/keyword)
        └────────────┬─────────────┘
              RRF fusion (merged ranking)
                     │
     Chat backend (FastAPI): rewrite query → retrieve → generate
     SQLite conversation memory ◄──────────┘
                     │
        ┌────────────┴─────────────┐
   MCP server (ask_invoice_question, summarize_recent_emails)
        │                          │
   Slack bot (Socket Mode,    Gmail (OAuth2, read-only)
     MCP client)
```

Three different input types converge into plain text through three different tools (no single tool handles all three), then diverge again into two parallel search indexes that get merged by rank rather than raw score. The chat backend and the MCP server share one core answer-generation function (`chat/core.py`) rather than duplicating logic across interfaces — the FastAPI endpoints, the Slack bot, and any future MCP client all go through the same code path.

---

## 3. Key engineering challenges

### 3.1 A BM25 tokenizer bug that silently broke exact-match search

Early hybrid-retrieval testing showed a query for an exact invoice number returning what looked like a correct top result — but inspecting the raw BM25 scores revealed every chunk in the corpus tied at nearly the same score, regardless of which invoice it belonged to. The cause: chunk text like `"invoice INV-70481:"` had the invoice number glued to a trailing colon, so a naive whitespace-split tokenizer never produced a token matching the query's `"inv-70481"` (no colon). The "correct" result had been an accident of list insertion order, not real retrieval.

The fix was a regex tokenizer (`[a-z0-9]+(?:-[a-z0-9]+)*`) that strips punctuation while preserving internal hyphens. Verified before/after with real BM25 scores: the three chunks actually about `INV-70481` went from tying with every other invoice's chunks (~0.31) to scoring far above them (~0.75) once the rare, distinguishing token could finally match.

### 3.2 Query rewriting: retrieval only ever sees the current message

The chat backend's conversation memory correctly resolved follow-up questions like "what was the total on *that* invoice?" — the LLM's final answer was right. But inspecting the retrieved sources for that follow-up showed chunks from *all three* invoices, not just the one being discussed, because retrieval only receives the raw current message and has no visibility into conversation history.

The fix: a small, separate Gemini call rewrites the vague question into a standalone one ("that invoice" → "invoice INV-70481") *before* retrieval runs, using the conversation history. Verified before/after: retrieved sources went from a mix of all three invoices to exclusively the correct one.

### 3.3 A three-way dependency conflict in the eval stack

Wiring up the real RAGAS library (rather than hand-rolling faithfulness/relevancy scoring) hit an unconditional import in `ragas.llms.base` for a deprecated `langchain_community` Vertex AI integration — one RAGAS doesn't even need for a Gemini-backed setup, but imports eagerly with no fallback. Downgrading `langchain-community` to restore that module broke `langchain-core` compatibility with `langchain-google-genai` in the other direction — a genuine three-way version conflict, not a one-line fix.

Rather than pin the whole dependency tree to an old, incompatible state, the fix was a small `sys.modules` stub providing dummy classes for the two missing symbols, sidestepping the conflict entirely without touching version pins elsewhere.

### 3.4 Proving the eval harness actually has teeth

Retrieval precision/recall and RAGAS scores are only meaningful if they can fail. Rather than trust a "looks reasonable" result, both were deliberately tested against known-bad input: a fabricated answer ("$999.0... and a 5-year warranty," neither fact real) scored faithfulness 0.00 while relevancy stayed at 0.90 — identical to the real answer's relevancy — proving the two metrics measure genuinely different things rather than moving together. Separately, an LLM-as-judge task-success check was run against both a correct and a deliberately broken two-turn conversation (wrong total substituted in), correctly returning PASS and FAIL respectively.

### 3.5 Real MCP client/server architecture, not a stub

The Slack integration is a genuine MCP client/server split: `mcp_server/server.py` exposes the chat backend as a tool over stdio; `slack_bot/bot.py` is the actual MCP client, holding one persistent session for its whole runtime rather than re-spawning the server (and re-indexing all the invoice data) on every incoming message. This was verified in stages: first a standalone MCP client script confirmed `list_tools`/`call_tool` worked before Slack was touched at all; then the live Slack bot was confirmed against real messages in a real workspace, with server-side logs cross-checked against the actual answer text to confirm the tool call — not just the LLM's general knowledge — produced the response.

### 3.6 HTML-only emails silently returning nothing

Extending the same schema-guided extraction technique from invoices to real Gmail messages worked immediately for one email (a LinkedIn newsletter) but silently returned an empty body for two others — a bank e-statement and an insurance statement, ironically the two most worth extracting structured data from. Both send HTML-only bodies with no `text/plain` part at all, which the original reader didn't account for. Fixed with an HTML-to-text fallback (strip tags, unescape entities) used only when no plain-text part exists — the same "different input types need different handling" lesson as Phase 1's PDF/scan/text-file fork, rediscovered independently in a new domain.

---

## 4. Engineering practices

- **Verify, don't assume.** Every phase was confirmed against real execution — real API responses, a real Slack workspace, a real Gmail inbox, real before/after metric values — rather than accepted because the code looked right.
- **Evals that can fail.** Retrieval metrics and RAGAS scores were tested against both correct and deliberately broken inputs, so a passing score means something.
- **Shared core logic across interfaces.** `chat/core.py`'s `answer_question()` is the single place that knows how to check memory, rewrite a query, retrieve, and generate — reused identically by the FastAPI endpoints and the MCP server, instead of three copies drifting apart.
- **Resilience for real API instability.** Transient `503` "model overloaded" errors from Gemini were hit repeatedly during development; addressed with a shared `tenacity` retry-with-backoff wrapper around every Gemini call, rather than manually retrying by hand each time.
- **Cost-aware provider choice.** Gemini was chosen over the Claude API specifically because the developer already had a paid Gemini plan and Claude API costs would have exceeded it — a deliberate, stated tradeoff rather than a default.
- **Least-privilege external access.** The Gmail integration requests only the read-only scope (`gmail.readonly`) — the code has no path to send, modify, or delete anything in the connected inbox.

---

## 5. Current state

All seven planned phases are complete except one deliberately deferred item (MRR/NDCG, more advanced rank-aware retrieval metrics beyond precision/recall — the core eval concept is covered, this is a refinement). The extraction pipeline, hybrid retrieval, chat backend (with memory, query rewriting, and streaming), the full eval suite, and both MCP integrations (Slack and Gmail) are built and verified working end-to-end. The Gmail OAuth app remains in Google's "Testing" mode (unverified, test-users-only) — appropriate for a personal portfolio project, would need Google's verification process for any real multi-user deployment.

---

## 6. Skills demonstrated

- **LLM/RAG application engineering** — structured extraction, hybrid dense+sparse retrieval with rank fusion, conversation-aware chat orchestration.
- **Agent evaluation** — golden datasets, retrieval precision/recall, RAGAS faithfulness/relevancy, LLM-as-judge task success, each validated against both correct and known-bad inputs.
- **Protocol and integration engineering** — genuine MCP client/server design, Slack Socket Mode, Gmail OAuth2, wiring multiple front-ends onto one shared backend.
- **Dependency and API debugging** — resolving a real three-way version conflict, adapting to breaking API behavior (model deprecation, tokenization edge cases, HTML-only content) discovered through live testing rather than documentation.
- **Engineering judgment** — cost-aware provider selection, least-privilege external access, and a verification-over-assumption discipline applied consistently across every phase.
