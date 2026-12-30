# AI Security Foundations

I built this for the **AccuKnox AI Security Engineer Trainee** assignment. It has my Python and SQLite ingestion scripts, an API score visualization, my notes on LLM chatbot architecture and my research on vector databases.

My implementation notes, test results, security trade-offs and answers (Problem Statement 1, Assignment 2 and Assignment 3) are all in [`NOTES.md`](./NOTES.md).

## Repository Structure

```text
ai-security-foundations/
├── ps1_basics/
│   ├── books_api_to_sqlite.py      # Task 1.1: Books REST API -> SQLite
│   ├── prepare_student_data.py     # Task 1.2: Trim UCI student-mat.csv -> students.json
│   ├── student_scores_chart.py     # Task 1.2: Student scores API -> bar chart (+ fallback)
│   └── users_csv_to_sqlite.py      # Task 1.3: Synthetic CSV users -> SQLite
├── data/
│   ├── students.json               # Offline backup for Task 1.2 (395 anonymized UCI records)
│   └── users.csv                   # Synthetic test CSV for Task 1.3 (20 @example.* rows)
├── outputs/
│   └── student_scores_chart.png    # Generated chart (G1, G2, G3 + overall avg)
├── NOTES.md                        # My notes, results, Q&A and assumptions
├── requirements.txt                # Python dependencies
└── .gitignore                      # Excludes .venv/ and local db/*.db files
```

*(I keep the local SQLite files in `db/` out of Git using `.gitignore`.)*

## Problem Statement 1: Quick Overview

| Task | Deliverable | What I Did |
| :--- | :--- | :--- |
| **1.1** | `ps1_basics/books_api_to_sqlite.py` | I call a REST API with a timeout and status check, clean the fields and insert them into SQLite with parameterized queries. |
| **1.2** | `ps1_basics/student_scores_chart.py` → [`outputs/student_scores_chart.png`](./outputs/student_scores_chart.png) | I fetch 395 UCI Student Performance math records (0–20 scale), with a fallback to `data/students.json`. Averages: `G1=10.91`, `G2=10.71`, `G3=10.42`, `Overall=10.68`. |
| **1.3** | `ps1_basics/users_csv_to_sqlite.py` | I import 20 synthetic `@example.*` rows into SQLite, handling the BOM, validating format and length, skipping duplicates with `INSERT OR IGNORE` and using parameterized queries. |
| **1.4** | [`notes_service.py`](https://github.com/Bhavani-0417/EduAI-suite/blob/main/backend/app/services/notes/notes_service.py) *(in `EduAI-suite`)* | My note upload pipeline, with a 10 MB read cap, private Cloudinary storage, in-memory decryption using `set_committed_value()`, owner-scoped RAG and failure cleanup. |
| **1.5** | [`migrate_notes_encryption.py`](https://github.com/Bhavani-0417/EduAI-suite/blob/main/backend/scripts/migrate_notes_encryption.py) *(in `EduAI-suite`)* | My encryption migration for PostgreSQL and ChromaDB. It runs as a dry run by default, keeps the existing embeddings and cuts down metadata. |

## Preview: Task 1.2 Chart

![Student Math Grades by Period (n=395)](./outputs/student_scores_chart.png)

## Setup and Run (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python ps1_basics/books_api_to_sqlite.py
python ps1_basics/student_scores_chart.py
python ps1_basics/users_csv_to_sqlite.py
```

## Assignments 2 and 3

- **Assignment 2:** My self-ratings, LLM chatbot architecture diagram and vector database choice are in [`NOTES.md`](./NOTES.md#assignment-2--llm-architecture--vector-databases).
- **Assignment 3:** I picked [`EduAI-suite`](https://github.com/Bhavani-0417/EduAI-suite) as my featured project. My 3-line challenge summary is in [`NOTES.md`](./NOTES.md#assignment-3--standout-project--3-line-challenge-summary).