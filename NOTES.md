# AI Security Foundations — Engineering Notes
Repository: `Bhavani-0417/ai-security-foundations`

## Problem Statement 1 — Task 1.1: Books API to SQLite
**Script:** `ps1_basics/books_api_to_sqlite.py`  
**Database:** `db/books.db` (ignored by Git via `.gitignore`)

### What It Does
Fetches book records from a public REST API, validates and cleans the response fields (such as title, author, and publication year), and stores them in a local SQLite database using parameterized SQL queries.
### How to Run
Run from the repository root with the virtual environment active:
```powershell
python ps1_basics/books_api_to_sqlite.py
```
### Design & Security Choices
- **Bounded API calls:** Uses `requests.get(..., timeout=...)` and checks HTTP status (`raise_for_status()`) before parsing JSON so the script fails fast instead of hanging or crashing on bad responses.
- **Parameterized SQL:** Inserts rows with `?` placeholders to keep untrusted API strings separate from SQL syntax.
- **Re-run safety & cleanup:** Resolves the database path relative to the repo root and closes the SQLite connection cleanly after writing.

## Problem Statement 1 — Task 1.2: Student Scores API to Bar Chart
**Scripts:** `ps1_basics/prepare_student_data.py`, `ps1_basics/student_scores_chart.py`  
**Data:** `data/students.json` (derived from UCI `student-mat.csv`)  
**Output:** `outputs/student_scores_chart.png`
### What It Does
Fetches 395 math student records from a live HTTPS GET endpoint (`https://dummyjson.com/c/876a-7a53-43e7-b4da`, with an automatic fallback to `data/students.json`), validates each record's grades (`G1`, `G2`, `G3`), computes per-period and overall averages, and saves a bar chart to `outputs/student_scores_chart.png`.
### How to Run
Run from the repository root with the virtual environment active:
```powershell
python ps1_basics/student_scores_chart.py
```
To test or swap endpoints without editing code, set the `STUDENT_SCORES_API_URL` environment variable before running.
### Dataset & API Provenance
- **Source:** UCI Machine Learning Repository — Student Performance (`student-mat.csv`, ID 320; P. Cortez & A. M. G. Silva, 2008; CC BY 4.0).
- **Scale & fields:** 395 real anonymized secondary school records; trimmed to `student_id`, `school`, `studytime`, `g1`, `g2`, and `g3` using Python's built-in `csv` module (avoiding `pandas`). Grades use a **0–20 scale**.
- **Mock API hosting:** Served via DummyJSON Custom Response (`GET`, HTTP `200`). Because free custom endpoints expire (~90 days), `data/students.json` is committed in the repo so the script stays reproducible offline or after expiry.
### Design & Security Choices
- **Bounded request with fallback:** Uses `requests.get(..., timeout=10)`, a custom `User-Agent`, `raise_for_status()`, and root-type checking (`isinstance(payload, list)`). On network/HTTP/schema failure, logs a `[WARN]` message and loads `data/students.json`.
- **Strict input validation:** Rejects non-dict rows, missing/non-string `student_id`, `None`, non-numeric values, booleans (`bool` subclasses `int` in Python), non-finite floats (`NaN`/`inf`), and scores outside `0–20`. Guards against empty valid sets before dividing.
- **Headless plotting:** Calls `matplotlib.use("Agg")` before importing `pyplot` so chart generation works in terminals and CI without a GUI, uses `Path(__file__).resolve().parent.parent` for directory-independent paths, and closes the figure with `plt.close(fig)`.
- **Readable aggregation:** Plots 3 period-average bars (`G1`, `G2`, `G3`) plus a dashed overall average line instead of 395 unreadable individual student bars.
### Results & Verification
- **Computed averages (0–20 scale, `n=395`):** `G1=10.91`, `G2=10.71`, `G3=10.42`, `Overall=10.68`.
- **Edge-case validation test:** Tested `validate_scores()` on 6 synthetic rows (`OK`, `None`, `'bad'`, `25`, `True`, `nan`) → `Valid: 1 Rejected: 5`.
- **Offline fallback test:** Overrode `STUDENT_SCORES_API_URL` with an invalid URL → caught HTTP `404`, logged warning, fell back to `local backup (students.json)`, and regenerated the chart cleanly.
### Bugs Hit & Fixed
- **Broken `matplotlib 3.10.9` install:** First import threw a circular `ImportError` on `_api`, and `pip uninstall`/`--force-reinstall` failed with `RECORD file not found` (likely left incomplete during an earlier `0.00 GB` disk-full event on `C:`). Manually removed the leftover `matplotlib` package, `.dist-info`, `mpl_toolkits`, and `pylab.py` entries from `.venv\Lib\site-packages` and reinstalled with `--no-cache-dir --no-deps matplotlib==3.10.9`.
- **Path / URI mistakes during setup:** Copied `student-mat.csv` from `Downloads` into `data/` after an initial `FileNotFoundError`, and stripped placeholder angle brackets (`<...>`) from the DummyJSON URL during PowerShell testing.

## Problem Statement 1 — Task 1.3: CSV User Data to SQLite
**Script:** `ps1_basics/users_csv_to_sqlite.py`  
**Input:** `data/users.csv` (20 synthetic rows using RFC 2606 `@example.*` domains)  
**Database:** `db/users.db` (ignored by Git via `.gitignore`)
### What It Does
Reads `name` and `email` entries from `data/users.csv` using Python's built-in `csv` module, normalizes and validates each row, inserts valid unique records into SQLite (`users` table) using parameterized queries, and prints the saved rows back from the database.
### How to Run
Run from the repository root with the virtual environment active:
```powershell
python ps1_basics/users_csv_to_sqlite.py
```
### Design & Security Choices
- **Synthetic PII-safe data:** Uses reserved `@example.com`, `@example.org`, and `@example.net` domains instead of real user records so no personal data is exposed in a public repository.
- **CSV parsing hygiene:** Opens with `utf-8-sig` (strips optional Excel BOM headers), verifies required `name`/`email` columns exist, and rejects rows with unexpected extra columns (`None in row`).
- **Validation & normalization:** Strips whitespace, lowercases emails, checks length caps (`120` chars for `name`, `254` for `email`), and validates format with `EMAIL_PATTERN`.
- **Parameterized SQL:** Inserts via `?` placeholders, keeping untrusted CSV text separate from SQL syntax (verified with `Test'; DROP TABLE users;--` stored literally as text).
- **Duplicate policy (`INSERT OR IGNORE`):** Enforces `email TEXT NOT NULL UNIQUE COLLATE NOCASE` and skips duplicates rather than using `INSERT OR REPLACE` (which deletes and re-inserts rows in SQLite, changing the `id` and risking silent overwrites). Intentional updates in production would use `ON CONFLICT(email) DO UPDATE`.
- **Directory-independent paths & cleanup:** Resolves paths via `Path(__file__).resolve().parent.parent` and closes the SQLite connection in a `finally` block.
### Results & Verification
- **Run 1:** `Rows read: 20 | Valid: 15 | Rejected: 5 | Inserted: 13 | Duplicates skipped: 2` (`13` rows stored).
  - Rejected: line 17 (`not-an-email`), line 18 (missing name), line 19 (missing email), line 20 (`user@invalid`), line 21 (unexpected extra columns).
  - Edge cases preserved: `O'Brien`, `"Nair, Vikram"`, `Soraia Méndez`, `Meera-Lakshmi`, `Farah Al-Mansoor`, `devon+alerts@example.com`, and `"Test'; DROP TABLE users;--"`.
- **Run 2 (idempotency):** `Rows read: 20 | Valid: 15 | Rejected: 5 | Inserted: 0 | Duplicates skipped: 15` (same `13` rows, `1.`–`13.`).
- **In-memory SQLi check:** Verified `init_db` and `insert_users` directly on `:memory:` → `Inserted: 1 | Duplicates: 0`, table intact.
### Production Note
- In a real service, logs would mask raw email addresses, database imports would run inside an explicit transaction (`with connect:`) for automatic rollback on batch failure, and any CSV re-export would guard against spreadsheet formula injection (leading `=`, `+`, `-`, `@`).
## Problem Statement 1 — Tasks 1.4 & 1.5: Existing Code Links (`EduAI-suite`)

These two files live in my separate public repository (`Bhavani-0417/EduAI-suite`) rather than inside `ai-security-foundations`.

### Task 1.4 — Most Complex Python Code
**File:** https://github.com/Bhavani-0417/EduAI-suite/blob/main/backend/app/services/notes/notes_service.py

- **What it does:** `upload_note()` orchestrates the full note ingestion pipeline—bounded 10 MB read (`MAX_NOTE_UPLOAD_BYTES + 1`), extension + content validation, private authenticated Cloudinary upload (`type="authenticated"`), PDF/OCR text extraction, Gemini classification/summary, overlapping chunking (`chunk_size=500`, `overlap=50`), ChromaDB indexing, and encrypted PostgreSQL persistence. `get_notes()` decrypts fields in memory using SQLAlchemy's `set_committed_value()` so ORM objects aren't marked dirty and accidentally flushed back as plaintext. `ask_question()` verifies ChromaDB `note_id` hits against PostgreSQL ownership (`Note.student_id == student_id`) before building prompt context.
- **Resilience & failure handling:** If indexing or DB persistence fails after uploading or writing chunks, the `except` block rolls back PostgreSQL and attempts compensating cleanup on both ChromaDB (`delete_from_collection()`) and Cloudinary (`destroy_authenticated_asset()`).
- **Known limitations noted for next iteration:** `db.refresh(note)` sits inside the same `try` block as `db.commit()` (a post-commit refresh failure would trigger external cleanup despite the committed row); `pytesseract.tesseract_cmd` uses a hardcoded Windows path instead of an env var; `chunk_text()` lacks an `overlap >= chunk_size` guard; and `os`/`Optional` imports are unused.

### Task 1.5 — Most Complex Database Code
**File:** https://github.com/Bhavani-0417/EduAI-suite/blob/main/backend/scripts/migrate_notes_encryption.py

- **What it does:** Coordinates an in-place encryption migration across **PostgreSQL** (`file_name`, `subject`, `topic`, `chapter`, `extracted_text`, `summary`) and **ChromaDB** (`BATCH_SIZE = 250`). Defaults to dry-run mode and requires `--apply` to write changes.
- **Data safety & security choices:** Preserves existing ChromaDB embeddings and IDs (`embeddings is None` guard, `.tolist()` conversion) so no re-embedding occurs; minimizes Chroma metadata down to `{"note_id": note_id}` or `{"legacy_unmapped": True}` (removing plaintext filenames); matches legacy chunks only when `owner + filename` resolves uniquely (`len(candidates) == 1`); encrypts orphaned `student_*` collections while marking them unlinked; and decrypts `note.file_name` inside `_note_lookup()` so re-runs stay resumable.
- **Known limitations noted for next iteration:** `if apply and changed and changed % 100 == 0:` runs outside the inner field loop (so batch commits can skip exact multiples of 100); PostgreSQL commits before ChromaDB runs (resumable on re-run via prefix checks, rather than atomic cross-store); the final `"Applied"` log prints the pre-scan count instead of the actual updated count; and embeddings remain unencrypted vector representations (requiring strict tenant scoping and disk-level protection on `CHROMA_PERSIST_DIR`).

## Assignment 2 — LLM, Architecture & Vector Databases

### Q1 — Skill Self-Rating (`LLM`, `Deep Learning`, `AI`, `ML`)

**Scale:** **A** = Can code independently · **B** = Can code under supervision · **C** = Little or no understanding

| Area | Rating | Reasoning |
| :--- | :--- | :--- |
| **LLM** | **B** | I built & ran CoT supervised fine-tuning and evaluation on an 8B DeepSeek reasoning model at Pi Dot AI to improve Math Reasoning accuracy and reduce hallucinations, plus RAG and LangGraph agent workflows in `EduAI-suite` and Insurance RAG System. Comfortable building LLM app/RAG pipelines independently; still growing on distributed pre-training and inference-kernel tuning. |
| **Deep Learning** | **B** | I can use pretrained models, embeddings, fine-tuning frameworks, and vision/pose pipelines (MediaPipe/OpenPose in FitForm AI), and understand core transformer/CNN ideas. Would still want guidance when designing custom architectures, loss functions, or distributed training loops from scratch. |
| **AI** | **A** | I am comfortable with building end-to-end applied AI systems independently: multi-step orchestration, tool routing, RAG ingestion, prompt design, OCR/vision integration, and FastAPI REST APIs (LangGraph, Gemini/Groq APIs). |
| **ML** | **A** |Completed B.Tech in AI & DS plus NPTEL Python for Data Science, comfortable building standard supervised/unsupervised pipelines, data validation, and evaluation workflows independently in Python. |

### Q2 — Key Architectural Components of an LLM-Based Chatbot (High-Level)

```mermaid
flowchart LR
    U[User / Client UI] --> GW[API Gateway<br/>Auth, Rate Limits, Validation]
    GW --> IG[Input Guardrails<br/>Prompt Injection & PII Checks]
    IG --> ORC[Orchestrator / Router<br/>LangGraph / State Machine]

    ORC <--> MEM[(Memory & State<br/>Short-Term Buffer + Long-Term DB)]
    ORC <--> RAG[RAG Retrieval<br/>Query Embed -> Search -> ACL Filter -> Rerank]
    ORC <--> TOOLS[Sandboxed Tools / APIs<br/>Least-Privilege Execution]

    RAG --> PB[Prompt Assembler<br/>System Policy + Delimited Context + Token Budget]
    MEM --> PB
    TOOLS --> PB

    PB --> LLM[LLM Inference Layer<br/>Model Routing, Timeouts, Fallback]
    LLM --> OG[Output Guardrails<br/>Secret/PII Redaction & Schema Check]
    OG --> GW

    GW -.-> OBS[Observability & Evals<br/>Redacted Logs, Traces, Feedback]
    ORC -.-> OBS
    LLM -.-> OBS
```

#### Component Breakdown
- **Client / UI Layer:** Chat interface handling login sessions, streaming output (SSE/WebSockets), feedback buttons, and clear timeout/error states.
- **API Gateway & Backend (e.g., FastAPI):** Auth, authorization, tenant identification, payload/schema validation, and per-user rate limits so one user cannot exhaust tokens or access another user's data.
- **Input Guardrails:** Length caps, PII detection/masking, and prompt-injection checks run *before* the model sees user text, treating untrusted input as data rather than control instructions.
- **Orchestrator / Agent Layer (e.g., LangGraph):** Routes each request (direct answer, RAG search, tool call, or clarifying question) and enforces retries, timeouts, and max step limits.
- **Memory & Conversation State:** Separates short-term memory (recent turns or rolling summary inside token limits) from long-term memory (persisted preferences/history strictly scoped per user with deletion support).
- **Knowledge & Retrieval Pipeline (RAG):**
  - *Offline ingestion:* Parse, clean, chunk with overlap, embed, and index with ownership metadata.
  - *Online retrieval:* Embed query, run similarity/hybrid search, filter by user permissions *before* building context, and optionally rerank.
- **Prompt Assembly:** Combines system policy, delimited reference chunks (marked as data, not instructions), conversation history, and user query within the token budget.
- **LLM Inference Layer:** Manages hosted/self-hosted model calls, generation settings (temperature, max tokens), retries/circuit breakers, and fallback routing.
- **Tool / Action Execution (Optional):** Executes external calls with strict parameter validation, least-privilege credentials, and human confirmation for state-changing actions.
- **Output Guardrails:** Validates structured JSON/schema formats, redacts accidental secrets or PII, and enforces refusal/safety policies before returning the response.
- **Observability, Evals & Feedback:** Redacted logs, request traces (latency, tokens, retrieval hits, tool errors), thumbs-up/down feedback, and evaluation checks for faithfulness, relevance, and prompt-injection resistance.

#### Personal Tie-In (`EduAI-suite`)
In `EduAI-suite`, enforcing tenant isolation meant verifying ChromaDB's returned `note_id` metadata against PostgreSQL ownership (`student_id`) before passing retrieved chunks to the LLM—showing why retrieval authorization shouldn't rely solely on the prompt.

### Q3 — Vector Databases: Concept, Hypothetical Problem & Choice

#### 1. What Is a Vector Database?
SQL databases are great at exact matches, numeric ranges, and joins, but weak at semantic meaning (e.g., matching *"I lost my access card"* with *"badge replacement procedure"*). A vector database pairs with an **embedding model** that maps text, images, or audio into numeric vectors (**embeddings**) so similar meanings sit close together.
- **Similarity search:** Uses metrics like cosine similarity, dot product, or Euclidean (L2) distance.
- **ANN indexing:** Uses Approximate Nearest Neighbor indexes (commonly **HNSW** or **IVF**) to search quickly at scale by trading a tiny bit of recall for much lower latency.
- **Metadata & hybrid search:** Stores structured fields (tenant ID, doc type, timestamp) alongside vectors so you can filter results and blend semantic search with keyword matching.
- **Library vs. database:** **FAISS** is a fast in-memory vector search library; a full vector database adds durable storage, CRUD updates/deletes, metadata filtering, backups, and access controls.

#### 2. Hypothetical Problem & Assumptions
- **Scenario:** A multi-tenant B2B compliance & policy Q&A assistant serving **200–500 small companies**.
- **Scale & churn:** ~1M total text chunks across internal HR handbooks, security policies, and SOC/ISO docs (~2,000–5,000 chunks per tenant). Docs are edited, added, and deleted weekly.
- **Key requirements:**
  1. **Strict tenant isolation** (Company A must never retrieve Company B's chunks).
  2. **Hybrid retrieval** (fuzzy questions like *"How long do we keep audit logs?"* plus exact codes like *"CC6.1"*).
  3. **Atomic updates/deletes** (text and vector chunks update together with no orphans).
  4. **Lean ops & security** (small team already running PostgreSQL for users, roles, and metadata).

#### 3. Choice & Justification: PostgreSQL + `pgvector`
- **Single transaction boundary:** Metadata, permissions, and embeddings live in one ACID database, preventing split-brain sync issues. *(Lesson from `EduAI-suite`: separate PostgreSQL + ChromaDB required manual rollback and migration scripts.)*
- **Built-in tenant isolation:** Existing PostgreSQL roles, foreign keys, backups, and **Row-Level Security (RLS)** apply directly to vectors—smaller attack surface than running a second database service.
- **Hybrid search in one query:** Combines `pgvector` (HNSW/IVF) with PostgreSQL full-text search for both semantic meaning and exact policy codes.
- **Lower ops cost at this scale:** One managed PostgreSQL instance handles ~1M chunks comfortably without extra network hops or dual-service drift.

**Trade-off / when to switch:** If vectors grew into tens/hundreds of millions, sustained heavy write-and-search QPS, or needed elastic sharding separate from transactional SQL load, switching to a dedicated vector engine (e.g., **Qdrant** or **Pinecone**) would make more sense.

#### 4. Quick Comparison

| Option | Strong At | Why Not Primary Here |
| :--- | :--- | :--- |
| **PostgreSQL + `pgvector`** *(Chosen)* | ACID consistency, RLS tenant isolation, hybrid SQL + full-text + vector, single ops boundary | Needs a dedicated engine once vectors scale into tens of millions+ |
| **FAISS** *(used in Insurance RAG)* | Fast raw similarity search in memory; great for static/batch datasets | Library, not a full DB—no built-in server, CRUD deletes, metadata filtering, or multi-tenant auth |
| **ChromaDB** *(used in EduAI Suite)* | Quick local prototyping and easy Python setup | Extra store to keep synced with PostgreSQL (split-brain & orphan risk) |
| **Dedicated Vector DB** (Qdrant / Pinecone) | Independent horizontal scaling, rich payload filtering for multi-million+ indexes | Adds extra infrastructure, sync pipeline, backup boundary, and cost before scale needs it |

---

## Assignment 3 — Standout Project & 3-Line Challenge Summary

**Project:** **EduAI Suite** (`https://github.com/Bhavani-0417/EduAI-suite`)

1. The hardest part of building EduAI Suite was keeping student note uploads, OCR/text extraction, ChromaDB embeddings, and PostgreSQL records in sync without leaking data or leaving orphaned files behind.
2. When I added encryption at rest for legacy notes, I had to build a resumable dry-run migration that encrypted text in both PostgreSQL and ChromaDB while preserving existing embeddings and stripping plaintext metadata.
3. On the runtime side, I used `set_committed_value()` to decrypt notes only in memory, added compensating cleanup for failed uploads, and verified vector `note_id` ownership against PostgreSQL before sending any context to the LLM.