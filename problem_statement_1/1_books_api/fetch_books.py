"""
Fetch books from the Open Library search API, save them in SQLite
and print whatever got stored.

Usage:
    python fetch_books.py              # default topic is "python"
    python fetch_books.py "security"   # any other search term
"""

import sqlite3
import sys
import time

import requests

API_URL = "https://openlibrary.org/search.json"
DB_FILE = "books.db"
LIMIT = 20
RETRIES = 3


def fetch_books(topic):
    params = {
        "q": topic,
        "limit": LIMIT,
        "fields": "title,author_name,first_publish_year",
    }
    # Open Library is slow now and then, so try a few times before giving up
    for attempt in range(1, RETRIES + 1):
        try:
            resp = requests.get(API_URL, params=params, timeout=20)
            resp.raise_for_status()
            break
        except requests.RequestException:
            if attempt == RETRIES:
                raise
            print(f"Request failed, retrying ({attempt}/{RETRIES - 1})...")
            time.sleep(2)

    books = []
    for doc in resp.json().get("docs", []):
        title = doc.get("title")
        if not title:
            continue
        # a book can have many authors, keep them as one comma separated string
        authors = ", ".join(doc.get("author_name", [])) or "Unknown"
        year = doc.get("first_publish_year")  # can be missing, stored as NULL
        books.append((title, authors, year))
    return books


def create_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            title            TEXT NOT NULL,
            author           TEXT NOT NULL,
            publication_year INTEGER,
            UNIQUE (title, author)
        )
        """
    )


def save_books(conn, books):
    # INSERT OR IGNORE so running the script twice does not duplicate rows
    cur = conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        books,
    )
    conn.commit()
    return cur.rowcount


def show_books(conn):
    rows = conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY id"
    ).fetchall()

    print(f"\n{'ID':<4} {'Title':<45} {'Author':<30} {'Year'}")
    print("-" * 86)
    for book_id, title, author, year in rows:
        print(f"{book_id:<4} {title[:43]:<45} {author[:28]:<30} {year or '-'}")
    print(f"\nTotal books in database: {len(rows)}")


def main():
    topic = sys.argv[1] if len(sys.argv) > 1 else "python"

    try:
        books = fetch_books(topic)
    except requests.RequestException as err:
        print(f"Could not fetch data from the API: {err}")
        sys.exit(1)

    print(f"Fetched {len(books)} books for '{topic}'")

    conn = sqlite3.connect(DB_FILE)
    try:
        create_table(conn)
        added = save_books(conn, books)
        print(f"Inserted {added} new rows into {DB_FILE}")
        show_books(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
