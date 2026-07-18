# Concepts & Interview Q&A Log

Living record for the extraction + hybrid-RAG + chat backend + Slack/Gmail MCP project (Ali Zia's assignment, 2026-07-15). Full brief: see `D:\mentorship-notes\project-ideas.md`.

**How this works:** for each phase, I (Claude) explain the concept and tradeoffs before we write code. After building, Salar explains it back in his own words like an interview answer. A concept only gets checked off once he's taught it back convincingly — not just once code runs.

Status legend: 🔲 not started · 🟡 explained/built, not yet taught back · ✅ taught back, interview-ready

---

## Phase 0 — Architecture & stack
- ✅ Why this architecture (extraction → hybrid RAG → chat → MCP) hangs together — taught back across several corrected passes (embed-then-store order, dense-vs-sparse roles, FastAPI's two separate jobs, RAGAS is offline not live, hybrid needs both indexes built + both searched + merged)
- ✅ Stack choice tradeoffs (language/framework/libraries) — decided: Python + FastAPI + ChromaDB (dense) + rank_bm25 (sparse), extending rag-api 2's pattern. LLM/embeddings: **Gemini API** (Salar has a paid plan; Claude API would cost more than his membership covers).

## Phase 1 — Structured extraction
- ✅ Text-layer PDFs vs scans fork (PyMuPDF for digital text, no AI needed) — taught back correctly after one correction (PyMuPDF is PDF-only, not a catch-all for all 3 input types)
- ✅ OCR fundamentals (Tesseract/pytesseract) — explained as the classic alternative, not what we're building
- ✅ Gemini vision as the extraction method (decided: Gemini-vision-only for scans, not Tesseract) — taught back correctly
- ✅ Schema-guided LLM extraction (structured output / forced JSON shape) — taught back correctly (null = genuinely missing & machine-checkable, vs unreliable in free-form prose)
- 🟡 How to evaluate extraction accuracy (hand-labeled examples, field-by-field) — informal spot-check done (all 3 sample docs, 100% field match against known ground truth); formal harness comes in Phase 4

## Phase 2 — Hybrid retrieval RAG
- ✅ Sparse retrieval (BM25) — what it captures — taught + verified on live query results
- ✅ Dense retrieval (embeddings) — what it captures — taught + verified on live query results
- ✅ Why hybrid beats either alone — taught back correctly in Phase 0, now demonstrated live (exact-code query favored sparse, paraphrase query favored dense)
- ✅ Fusion/reranking strategies (RRF) — explained with worked numeric example, built and running
- ✅ Chunking strategy tradeoffs — explained (per-section chunking from structured Phase 1 output); taught back correctly (dense side)
- ✅ BM25 tokenization gotcha + IDF weighting mechanism (bonus, found during teach-back, not originally planned): naive whitespace-split tokenization treats "inv-70481:" and "inv-70481" as different tokens — punctuation stuck to a word silently breaks exact-match search. Fixed with a regex tokenizer; verified before/after with real scores. Taught back correctly on the second pass: rare words (low document frequency) get large IDF weight and drive score jumps, common words get near-zero weight — this is why fixing the tokenizer let the 3 real INV-70481 chunks jump ahead together instead of tying with every other chunk.
- ✅ Bonus: added retry-with-backoff (tenacity) around all Gemini calls after hitting repeated transient 503 "high demand" errors — real production resilience pattern, not just a workaround.

## Phase 3 — Chat backend
- ✅ RAG orchestration / request flow — built and verified live (retrieve -> prompt -> Gemini -> store -> respond)
- ✅ Conversation memory & context management — SQLite-backed, verified with a real 2-turn conversation ("that invoice" correctly resolved)
- ✅ API design for a chat backend — FastAPI POST /chat with Pydantic request/response models
- ✅ Bonus (found via honest limitation-check, not originally planned): query rewriting — retrieval only sees the current message, not conversation history, so follow-up questions ("that invoice") retrieved wrong/mixed sources until we added a rewrite-before-retrieval step. Verified before/after: sources went from mixed-invoice to all-correct-invoice. Took several corrective rounds to land: initial confusion between /chat vs /chat/stream and the rewrite-before-retrieval ordering, then between the 2 separate Gemini calls (rewrite outputs a question, generate outputs an answer) vs one merged call. Landed after concrete before/after examples with real test data + explicit input/output framing per call.
- ✅ Streaming responses — /chat/stream built with generate_content_stream + FastAPI StreamingResponse, verified with a real request

## Phase 4 — Evals
- ✅ Golden example datasets — what makes a good one; built one for our own invoices (we know ground truth since we made the data)
- ✅ Retrieval metrics: precision/recall — taught, computed by hand correctly (2/5=40%, 2/4=50%), then built + ran for real (100/100 on exact-code queries, 33% precision on the noisy "junction boxes" query)
- 🔲 MRR/NDCG (rank-aware metrics, more advanced than precision/recall)
- ✅ RAGAS metrics concept: faithfulness (true to source) vs answer relevancy (addresses the actual question) — taught back correctly with a cleanly-separated example after an initial blurry example muddied both together
- ✅ Real RAGAS library wired up (not hand-rolled) — hit a genuine ragas/langchain-community/langchain-core 3-way version conflict (ragas unconditionally imports a deprecated Vertex AI integration it doesn't even need); fixed with a small sys.modules stub rather than downgrading core deps. Verified with a real vs. fabricated answer: faithfulness correctly dropped 1.00 -> 0.00 on the fabricated answer while relevancy stayed identical (0.90 -> 0.90) — real data confirming the faithfulness/relevancy distinction.
- ✅ Agent-level evals (LLM-as-judge, task success) — built judge_task_success(), verified with a real correct 2-turn conversation (PASS) and a deliberately broken one with a wrong total (FAIL, correctly caught)

## Phase 5 — Slack MCP
- ✅ MCP protocol basics (what problem it solves, client/server model) — explained in Phase 0, confirmed by Salar's own generalization to WhatsApp/Facebook (not just Slack)
- ✅ Building an MCP server — FastMCP exposing ask_invoice_question as one tool, reusing chat/core.py's shared answer_question() logic. Verified with a standalone MCP client test (list_tools + call_tool) before touching Slack at all.
- ✅ Slack app/bot setup & wiring into the chat backend — Socket Mode (no public URL needed), slack-bolt AsyncApp as the actual MCP client, one persistent MCP session for the bot's lifetime (not re-spawned per message). Hit and fixed two real setup snags: sys.path missing in the server subprocess, and a timing confusion (old Slack messages predating the bot's startup). Verified fully live: real Slack message -> MCP tool call -> correct retrieved answer posted back to the thread.

## Phase 6 — Gmail MCP (optional)
- ✅ Gmail API/OAuth basics (read-only scope, Desktop OAuth client, test-user gating in Testing mode) — real setup walked through end to end, including two real errors hit and fixed (access_denied from a missing test user; app not yet added to the new "Audience" UI location)
- ✅ Extracting structured info from emails — schema-guided extraction (same Phase 1 technique, generalized to a new domain: EmailSummary instead of Invoice) verified against 3 real, diverse emails (LinkedIn newsletter, MCB bank eStatement, Jubilee Life insurance statement) with correct results
- ✅ Bonus (found via real testing, not planned): HTML-only email bodies — 2 of 3 real emails had no text/plain part at all, silently returning empty body text, until we added an HTML-with-tags-stripped fallback. Same lesson pattern as Phase 1's "PyMuPDF is PDF-only": different content needs different handling, verified by hitting it live.
- ✅ Wired into MCP as a second tool (summarize_recent_emails) on the same server as the invoice tool, verified via a real MCP client call

## Phase 7 — Case study writeup
- ✅ Case study drafted and matches aoe2-replay-coach's quality bar — same structure (overview table, architecture diagram, numbered challenges, practices, current state, skills), grounded in the real bugs/fixes/verifications from this project rather than generic claims
