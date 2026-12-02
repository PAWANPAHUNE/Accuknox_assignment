"""Task 1: fetch books from a REST API, store them in SQLite, display them.

API: Open Library search (free, no key needed).
Re-running is safe: a unique index on (title, author, year) + INSERT OR IGNORE
means the same book is never stored twice.
"""
import sqlite3
import sys
from typing import Any, Dict, List, Tuple

import requests

API_URL = "https://openlibrary.org/search.json"
DEFAULT_DB = "books.db"
DEFAULT_QUERY = "python"
DEFAULT_LIMIT = 20
REQUEST_TIMEOUT_SECONDS = 15

Book = Tuple[str, str, Any]  # (title, author, publication_year)


def parse_books(payload: Dict[str, Any]) -> List[Book]:
    """Turn the API JSON into (title, author, year) tuples, tolerating missing fields."""
    books = []
    for doc in payload.get("docs", []):
        title = doc.get("title")
        if not title:
            continue
        authors = doc.get("author_name") or ["Unknown"]
        books.append((title, ", ".join(authors), doc.get("first_publish_year")))
    return books


def fetch_books(query: str = DEFAULT_QUERY, limit: int = DEFAULT_LIMIT) -> List[Book]:
    response = requests.get(
        API_URL,
        params={"q": query, "limit": limit, "fields": "title,author_name,first_publish_year"},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return parse_books(response.json())


def save_books(books: List[Book], db_path: str = DEFAULT_DB) -> int:
    """Insert books, skipping duplicates. Returns how many new rows were added."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS books (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   author TEXT NOT NULL,
                   publication_year INTEGER)"""
        )
        # A plain UNIQUE constraint treats NULLs as distinct, so a book with no
        # year would be re-inserted on every run. COALESCE makes NULL compare equal.
        conn.execute(
            """CREATE UNIQUE INDEX IF NOT EXISTS ux_books
               ON books (title, author, COALESCE(publication_year, 0))"""
        )
        before = conn.total_changes
        conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            books,
        )
        return conn.total_changes - before


def list_books(db_path: str = DEFAULT_DB) -> List[Book]:
    with sqlite3.connect(db_path) as conn:
        return conn.execute(
            "SELECT title, author, publication_year FROM books "
            "ORDER BY publication_year IS NULL, publication_year, title"
        ).fetchall()


def format_table(books: List[Book]) -> str:
    lines = [f"{'Title':45} {'Author':30} Year", "-" * 85]
    for title, author, year in books:
        lines.append(f"{title[:44]:45} {author[:29]:30} {year if year else '-'}")
    lines.append(f"\n{len(books)} books stored")
    return "\n".join(lines)


def main() -> int:
    try:
        books = fetch_books()
    except requests.RequestException as error:
        print(f"Could not fetch books from the API: {error}", file=sys.stderr)
        return 1
    added = save_books(books)
    print(f"Fetched {len(books)} books, {added} new.\n")
    print(format_table(list_books()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
