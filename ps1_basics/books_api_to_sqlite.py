import requests
import sqlite3
from pathlib import Path

url = 'https://openlibrary.org/search.json'
params = {
    "q": "agentic ai",
    "fields" : "key,title,author_name,first_publish_year",
    "limit" : 5,
}
response = requests.get(url, params=params, headers={"User-Agent": "ai-security-foundations"}, timeout=10)
response.raise_for_status()
data = response.json()
print("Matches found:", data.get("numFound"))

Path("db").mkdir(exist_ok=True)
connect = sqlite3.connect("db/books.db")
try:
    connect.execute(""" CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        work_key TEXT NOT NULL UNIQUE,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        publish_year INTEGER)""")
    for book in data.get("docs", []):
        work_key = book.get("key")
        title = book.get("title")
        if not work_key or not title:
            continue
        authors = book.get("author_name") or ["Unknown"]
        author_text = ", ".join(authors)
        year = book.get("first_publish_year")
        connect.execute(
            """ INSERT OR IGNORE INTO books (work_key, title, author, publish_year)
            VALUES (?, ?, ?, ?) """, (work_key, title, author_text, year),
        )
    connect.commit()
    rows = connect.execute(
        "SELECT id, title, author, publish_year FROM books ORDER BY id"
    ).fetchall()
    print(f"\n Saved in SQLite ({len(rows)} rows):")
    for book_id, title, author, year in rows:
        print(f"{book_id}. {title} | {author} | {year if year is not None else 'N/A'}")
finally:
    connect.close()


