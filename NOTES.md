## Problem Statement 1 — Task 1.1: Open Library API to SQLite

**Script:** `ps1_basics/books_api_to_sqlite.py`  
**Database:** `db/books.db` (ignored by Git via `.gitignore`)

### What It Does
Queries the Open Library Search API (`https://openlibrary.org/search.json`) for `"agentic ai"` (limit `5`), stores the returned records in a local SQLite database (`books` table), and reads the saved rows back from SQLite to print them.

### How to Run
Run from the repository root with the virtual environment active:
```powershell
python ps1_basics/books_api_to_sqlite.py