## Problem Statement 1 — Task 1.1: Open Library API to SQLite

**Script:** `ps1_basics/books_api_to_sqlite.py`  
**Database:** `db/books.db` (ignored by Git via `.gitignore`)

### What It Does
Queries the Open Library Search API (`https://openlibrary.org/search.json`) for `"agentic ai"` (limit `5`), stores the returned records in a local SQLite database (`books` table), and reads the saved rows back from SQLite to print them.

### How to Run
Run from the repository root with the virtual environment active:
```powershell
python ps1_basics/books_api_to_sqlite.py

## Problem Statement 1 — Task 1.2: Student Scores API to Bar Chart

**Scripts:** `ps1_basics/prepare_student_data.py`, `ps1_basics/student_scores_chart.py`  
**Data:** `data/students.json` (derived from UCI `student-mat.csv`)  
**Output:** `outputs/student_scores_chart.png`

### What It Does
Fetches 395 anonymized math student records from a live HTTPS GET endpoint (`https://dummyjson.com/c/876a-7a53-43e7-b4da`, with an automatic fallback to `data/students.json`), validates each record's grades (`G1`, `G2`, `G3`), computes per-period and overall averages, and saves a bar chart to `outputs/student_scores_chart.png`.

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
- **Broken `matplotlib 3.10.9` install:** First import threw a circular `ImportError` on `_api`, and `pip uninstall`/`--force-reinstall` failed with `RECORD file not found` (likely left incomplete during an earlier `0.00 GB` disk-full event on `C:`). Manually removed the leftover `matplotlib` package, `.dist-info`, `mpl_toolkits`, and `pylab.py` entries from `.venv\Lib\site-packages` and reinstalled with `--no-cache-dir --no-deps matplotlib==3.10.9` (keeping `requirements.txt` unchanged).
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

### Production Note
- In a real service, logs would mask raw email addresses, database imports would run inside an explicit transaction (`with connect:`) for automatic rollback on batch failure, and any CSV re-export would guard against spreadsheet formula injection (leading `=`, `+`, `-`, `@`).