# AI Security Foundations — Engineering Notes
Repository: `Bhavani-0417/ai-security-foundations`

## Problem Statement 1 — Task 1.1: Books API to SQLite
**Script:** `ps1_basics/books_api_to_sqlite.py`  
**Database:** `db/books.db` (ignored by Git via `.gitignore`)

### What It Does
This script fetches book records from a public REST API, validates and cleans fields (such as title, author, and publication year), and stores them in a local SQLite database using parameterized SQL queries.
### How to Run
I run it from the repository root with the virtual environment active:
```powershell
python ps1_basics/books_api_to_sqlite.py
```
### Design & Security Choices
- **Bounded API calls:** I use `requests.get(..., timeout=...)` and check the HTTP status (`raise_for_status()`) before parsing JSON, so the script fails fast instead of hanging or crashing on bad responses.
- **Parameterized SQL:** I insert rows with `?` placeholders, which keeps untrusted API strings separate from SQL.
- **Re-run safety & cleanup:** I resolve the database path from the repo root and close the SQLite connection cleanly after writing.

## Problem Statement 1 — Task 1.2: Student Scores API to Bar Chart
**Scripts:** `ps1_basics/prepare_student_data.py`, `ps1_basics/student_scores_chart.py`  
**Data:** `data/students.json` (derived from UCI `student-mat.csv`)  
**Output:** `outputs/student_scores_chart.png`
### What It Does
This fetches 395 math student records from a live HTTPS GET endpoint (`https://dummyjson.com/c/876a-7a53-43e7-b4da`, with an automatic fallback to `data/students.json`). It validates each record's grades (`G1`, `G2`, `G3`), calculates the per-period and overall averages, and saves a bar chart to `outputs/student_scores_chart.png`.
### How to Run
I run it from the repository root with the virtual environment active:
```powershell
python ps1_basics/student_scores_chart.py
```
To test or swap endpoints without editing the code, I set the `STUDENT_SCORES_API_URL` environment variable before running.
### Dataset & API Provenance
- **Source:** UCI Machine Learning Repository — Student Performance (`student-mat.csv`, ID 320; P. Cortez & A. M. G. Silva, 2008; CC BY 4.0).
- **Scale & fields:** 395 real anonymized secondary school records. I trimmed to `student_id`, `school`, `studytime`, `g1`, `g2`, and `g3` using Python's built-in `csv` module (avoiding `pandas`). Grades use a **0–20 scale**.
- **Mock API hosting:** I serve the data through a DummyJSON Custom Response (`GET`, HTTP `200`). Because free custom endpoints expire (~90 days), `data/students.json` is committed in the repo so the script stays reproducible offline or after expiry.
### Design & Security Choices
- **Bounded request with fallback:** I use `requests.get(..., timeout=10)`, a custom `User-Agent`, `raise_for_status()`, and a root-type checking (`isinstance(payload, list)`). If the network, HTTP or schema check fails, it logs a `[WARN]` message and loads `data/students.json`.
- **Strict input validation:** I reject non-dict rows, a missing or non-string `student_id`, `None`, non-numeric values, booleans (because `bool` is a subclass of `int` in Python), non-finite floats (`NaN`/`inf`), and scores outside `0–20`. I also check for an empty valid set before dividing.
- **Headless plotting:** I call `matplotlib.use("Agg")` before importing `pyplot` so charts generate in terminals and CI without a GUI. Paths come from `Path(__file__).resolve().parent.parent`so they don't depend on the current directory, and I close the figure with `plt.close(fig)`.
- **Readable aggregation:** I plot three average bars(`G1`, `G2`, `G3`) and a dashed line for the overall average, instead of 395 unreadable student bars.
### Results & Verification
- **Averages (0–20 scale, `n=395`):** `G1=10.91`, `G2=10.71`, `G3=10.42`, `Overall=10.68`.
- **Validation test:** Tested `validate_scores()` on 6 synthetic rows (`OK`, `None`, `'bad'`, `25`, `True`, `nan`) → `Valid: 1 Rejected: 5`.
- **Offline fallback test:** I pointed  `STUDENT_SCORES_API_URL` to an invalid URL. It caught the HTTP `404`, logged warning, fell back to `local backup (students.json)`, and regenerated the chart cleanly.
### Bugs Hit & Fixed
- **Broken `matplotlib 3.10.9` install:** The first import threw a circular`ImportError` on `_api`, and `pip uninstall`/`--force-reinstall` failed with `RECORD file not found`.The install was likely left incomplete when my `C:` drive ran out of space (`0.00 GB`). earlier. I manually removed the leftover `matplotlib` package, `.dist-info`, `mpl_toolkits`, and `pylab.py` entries from `.venv\Lib\site-packages` and reinstalled with `--no-cache-dir --no-deps matplotlib==3.10.9`.

## Problem Statement 1 — Task 1.3: CSV User Data to SQLite
**Script:** `ps1_basics/users_csv_to_sqlite.py`  
**Input:** `data/users.csv` (20 synthetic rows using RFC 2606 `@example.*` domains)  
**Database:** `db/users.db` (ignored by Git via `.gitignore`)
### What It Does
This reads `name` and `email` entries from `data/users.csv` using Python's built-in `csv` module, normalizes and validates each row, inserts valid unique records into SQLite (`users` table) using parameterized queries, and prints the saved rows back from the database.
### How to Run
I run it from the repository root with the virtual environment active:
```powershell
python ps1_basics/users_csv_to_sqlite.py
```
### Design & Security Choices
- **Synthetic PII-safe data:** I use the reserved `@example.com`, `@example.org`, and `@example.net` domains instead of real user records so no personal data is exposed in a public repository.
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

- **What it does:** In this service, `upload_note()` handles the whole notes upload pipeline. I limit the file read to 10MB(reading up to `MAX_NOTE_UPLOAD_BYTES + 1` to catch oversized files), check both the extension and the content, and upload the file to Cloudinary as a private asset (`type="authenticated"`). Then I extract the text using PDF parsing or OCR, use Gemini to classify and summarize it, split it into overlapping chunks (`chunk_size=500`, `overlap=50`), index them in ChromaDB and save the note in PostgreSQL with encryption.
In `get_notes()`, I decrypt the fields in memory using SQLAlchemy's `set_committed_value()`. This way, the ORM doesn't treat the objects as modified and accidentally write plaintext back to the db.
In `ask_question()`, I don't blindly trust the `note_id` results from ChromaDB. I first check PostgreSQL that each note belongs to the student (`Note.student_id == student_id`), and only then add it to the prompt context.
- **How I Handle Failures:**
If indexing or saving fails after uploading or writing chunks, I roll back the PostgreSQL transaction and try to clean up both ChromaDB (`delete_from_collection()`) and Cloudinary (`destroy_authenticated_asset()`), so I'm not left with orphaned data.
- **What I'd improve next** `db.refresh(note)` is in the same `try` block as `db.commit()`.If the refresh fails after a successful commit, the cleanup would still delete the external data even though the record is saved.
The `pytesseract.tesseract_cmd` path is hardcoded for Windows. I'd move it to an environment variable.
`chunk_text()` doesn't guard against `overlap >= chunk_size`. There are unused `os` and `Optional` imports to remove.
### Task 1.5 — Most Complex Database Code
**File:** https://github.com/Bhavani-0417/EduAI-suite/blob/main/backend/scripts/migrate_notes_encryption.py

- **What it does:** This script encrpts existing notes in place, across both **PostgreSQL** (`file_name`, `subject`, `topic`, `chapter`, `extracted_text`, `summary`) and **ChromaDB** (`BATCH_SIZE = 250`). It runs as a dry run by default, so nothing changes unless I pass `--apply`. 
- **How I keep the data safe:** 
I reuse existing ChromaDB and embeddings (with an `embeddings is None` guard and  `.tolist()` conversion) so nothing has to be re-embedded.
I minimize the Chroma metadata down to just `{"note_id": note_id}` or `{"legacy_unmapped": True}` which removes the plaintext filenames.
I link old chunks to a note only when the owner and filename point to exactly one match (`len(candidates) == 1`). I didn't want to guess.
Orphaned `student_*` collections still get encrypted, but I mark them as unlinked. `_note_lookup()` decrypts `note.file_name` before matching, so I can safely re-run the script if it stops midway.
- **What I'd improve next:** The `if apply and changed and changed % 100 == 0:` check sists outside the inner field loop (so batch commits can skip exact multiples of 100); 
PostgreSQL commits before ChromaDB runs, so the two aren't atomic. Prefix checks let me resume by re-running.The final `"Applied"` log shows the pre-scan count, not the number actually updated.
The embeddings themselves aren't encrypted, so I need strict tenant scoping and disk-level protection on `CHROMA_PERSIST_DIR`.

## Assignment 2 — LLM, Architecture & Vector Databases

### Q1 — Skill Self-Rating (`LLM`, `Deep Learning`, `AI`, `ML`)

**Scale:** **A** = I can code independently · **B** = I can code under supervision · **C** = Little or no understanding

| Area | Rating | Reasoning |
| :--- | :--- | :--- |
| **LLM** | **B** | At Pi Dot AI, I built & ran CoT supervised fine-tuning and evaluation on an 8B DeepSeek reasoning model to improve math reasoning accuracy and reduce hallucinations. I've also built RAG and LangGraph agent workflows in `EduAI-suite` and an Insurance RAG System. I can build LLM apps and RAG pipelines on my own, but I'm still learning distributed pre-training and inference-kernel tuning. |
| **Deep Learning** | **B** | I can work with pretrained models, embeddings, fine-tuning frameworks and vision/pose pipelines (MediaPipe/OpenPose in FitForm AI), and I understand the core ideas behind transformers and CNNs. I'd still want some guidance to design custom architectures, loss functions or distributed training loops from scratch. |
| **AI** | **A** | I can build applied AI systems end to end on my own, including multi-step orchestration, tool routing, RAG ingestion, prompt design, OCR/vision integration and FastAPI REST APIs, using LangGraph and the Gemini and Groq APIs. |
| **ML** | **A** |I've completed my B.Tech in AI & DS and the NPTEL Python for Data Science course. I can build standard supervised and unsupervised pipelines, validate data and run evaluations independently in Python. |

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

#### How I Break It Down
- **Client / UI Layer:** This is the chat screen. It handles login sessions, streams the response (SSE/WebSockets), collects feedback and shows clear timeout or error messages.
- **API Gateway & Backend (e.g., FastAPI):** Here I check who the user is, what they're allowed to access and whether the request is valid. I also rate-limit each user, so one person can't use up all the tokens.
- **Input Guardrails:** Before the model sees anything, I cap the input length, mask PII and check for prompt injection. User text is treated as data, not as instructions.
- **Orchestrator / Agent Layer (e.g., LangGraph):** This decides what to do with each request: answer directly, search with RAG, call a tool or ask a clarifying question. It also controls retries, timeouts and step limits.
- **Memory & Conversation State:** Short-term memory holds recent turns or a rolling summary. Long-term memory stores preferences and history, kept separate for each user and deletable.
- **RAG Pipeline:**
  - *Offline:* I parse, clean and chunk the documents with overlap, then embed and index them with ownership metadata.
  - *Online:* I embed the query, run similarity or hybrid search, filter by the user's permissions before building context, and rerank if needed.
- **Prompt Assembly:** I combine the system policy, retrieved chunks (clearly marked as data), chat history and the user's question within the token budget.
- **LLM Inference Layer:** This handles the model calls, settings like temperature and max tokens, retries, circuit breakers and fallback models.
- **Tool & Action (Optional):** External calls get strict parameter validation and only the permissions they need. Anything that changes data needs the user's confirmation.
- **Output Guardrails:** Before replying, I check the output format, redact any leaked secrets or PII and apply safety policies.
- **Observability, Evals & Feedback:** I track redacted logs, latency, token usage, retrieval hits and tool errors, along with user feedback. I also evaluate faithfulness, relevance and resistance to prompt injection.

#### From My Project (`EduAI-suite`)
In `EduAI-suite`, I check the `note_id` results from ChromaDB against ownership in PostgreSQL (`student_id`) before passing any chunks to the LLM. My takeaway is that access control shouldn't depend on the prompt alone.

### Q3 — Vector Databases (Concept, Hypothetical Problem & Choice)

#### 1. What Is a Vector Database?
SQL databases are great at exact matches, ranges and joins, but they aren't good at understanding meaning. For example, they won't easily connect "I lost my access card" with "badge replacement procedure". A vector database works with an embedding model, which turns text, images or audio into numbers (embeddings) so that similar meanings end up close together.
- **Similarity search:** It compares vectors using cosine similarity, dot product or Euclidean (L2) distance.
- **ANN indexing:** It Uses Approximate Nearest Neighbor indexes (commonly **HNSW** or **IVF**) to search quickly at scale by trading a tiny bit of recall for much lower latency.
- **Metadata & hybrid search:** I can store fields like tenant ID, document type and timestamp, filter on them, and combine semantic search with keyword matching.
- **Library vs. database:** **FAISS** is a fast vector search library. A full vector database also gives durable storage, updates and deletes, metadata filtering, backups and access control.

#### 2. Hypothetical Problem & Assumptions
- **Scenario:** A compliance and policy Q&A assistant used by **200–500 small companies**.
- **Scale:** Around 1M text chunks from HR handbooks, security policies and SOC/ISO documents (about 2,000–5,000 per company), with changes every week.
- **Key requirements:**
  1. **Strict tenant isolation:** Company A must never see Company B's data.
  2. **Hybrid retrieval:** It should handle questions like "How long do we keep audit logs?" and exact codes like "CC6.1".
  3. **Atomic updates & deletes:** Text and vectors change together, with no orphans.
  4. **Simple Operations:** A small team that already runs PostgreSQL.

#### 3. My Choice: PostgreSQL + `pgvector`
- **Single transaction boundary:** Metadata, permissions, and embeddings stay in one ACID database,so they don't go out of sync. I learned this from EduAI Suite, where using PostgreSQL and ChromaDB separately meant writing manual cleanup and migration code.
- **Built-in tenant isolation:** Existing PostgreSQL roles, foreign keys, backups, and **Row-Level Security (RLS)** apply directly to vectors too.
- **Hybrid search in one query:** It Combines `pgvector` (HNSW/IVF) with PostgreSQL full-text search for both semantic meaning and exact policy codes.
- **Lower cost:** One managed PostgreSQL instance can handle  ~1M chunks comfortably without extra network hops or dual-service drift.

**Trade-off / when to switch:** If I reached tens or hundreds of millions of vectors, had heavy read and write traffic, or needed to scale search separately, I'd move to Qdrant or Pinecone.

#### 4. Quick Comparison

| Option | Strong At | Why It's Not My Main Choice Here |
| :--- | :--- | :--- |
| **PostgreSQL + `pgvector`** *(Chosen)* | ACID consistency, RLS , hybrid search, one system to run | May need a dedicated engine at tens of millions of vectors or more |
| **FAISS** *(I used in Insurance RAG)* | Fast raw similarity search in memory; great for static/batch datasets | It's a library, with no built-in server, metadata filtering or access control, and limited delete support |
| **ChromaDB** *(I used in EduAI Suite)* | Quick local prototyping and easy Python setup | Extra store to keep synced with PostgreSQL (split-brain & orphan risk) |
| **Dedicated Vector DB** (Qdrant / Pinecone) | Independent horizontal scaling, rich payload filtering for multi-million+ indexes | Adds extra infrastructure, sync pipeline, backup boundary, and cost before scale needs it |

---

## Assignment 3 — Standout Project & 3-Line Challenge Summary

**Project:** **EduAI Suite** (`https://github.com/Bhavani-0417/EduAI-suite`)

1. The hardest part of building EduAI Suite was keeping student note uploads, OCR/text extraction, ChromaDB embeddings, and PostgreSQL records in sync without leaking data or leaving orphaned files behind.
2. When I added encryption at rest for legacy notes, I had to build a resumable dry-run migration that encrypted text in both PostgreSQL and ChromaDB while preserving existing embeddings and stripping plaintext metadata.
3. In the app, I used `set_committed_value()` to decrypt notes only in memory, added compensating cleanup for failed uploads, and verified vector `note_id` ownership against PostgreSQL before sending any context to the LLM.