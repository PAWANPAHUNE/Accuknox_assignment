"""Task 3: import users (name, email) from a CSV file into SQLite.

Blank names, malformed emails and duplicate emails are skipped and counted
instead of crashing the whole import.

Usage:
    python task3_csv_to_sqlite.py [users.csv]
"""
import csv
import re
import sqlite3
import sys
from typing import List, NamedTuple, Optional, Tuple

DEFAULT_CSV = "data/users.csv"
DEFAULT_DB = "users.db"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ImportResult(NamedTuple):
    inserted: int
    skipped: int


def clean_row(row: dict) -> Optional[Tuple[str, str]]:
    """Return (name, lowercase email) for a valid row, otherwise None."""
    name = (row.get("name") or "").strip()
    email = (row.get("email") or "").strip().lower()
    if not name or not EMAIL_PATTERN.match(email):
        return None
    return name, email


def import_users(csv_path: str = DEFAULT_CSV, db_path: str = DEFAULT_DB) -> ImportResult:
    inserted = skipped = 0
    with sqlite3.connect(db_path) as conn, open(csv_path, newline="", encoding="utf-8") as handle:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS users (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT NULL,
                   email TEXT NOT NULL UNIQUE)"""
        )
        for row in csv.DictReader(handle):
            cleaned = clean_row(row)
            if cleaned is None:
                skipped += 1
                continue
            cursor = conn.execute("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", cleaned)
            inserted += cursor.rowcount
            skipped += 1 - cursor.rowcount
    return ImportResult(inserted, skipped)


def list_users(db_path: str = DEFAULT_DB) -> List[tuple]:
    with sqlite3.connect(db_path) as conn:
        return conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()


def main(argv: List[str]) -> int:
    csv_path = argv[1] if len(argv) > 1 else DEFAULT_CSV
    try:
        result = import_users(csv_path)
    except OSError as error:
        print(f"Could not read {csv_path}: {error}", file=sys.stderr)
        return 1
    for user in list_users():
        print(user)
    print(f"\nInserted {result.inserted}, skipped {result.skipped}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
