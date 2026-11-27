"""
Read users from a CSV file (name, email) and insert them into SQLite.

Rows with a missing name or a broken email are skipped, and an email
that is already in the table is not inserted again.

Usage:
    python import_users.py              # reads users.csv
    python import_users.py other.csv
"""

import csv
import re
import sqlite3
import sys

DB_FILE = "users.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_users(csv_path):
    valid, skipped = [], []

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"name", "email"} <= set(reader.fieldnames):
            raise ValueError("CSV must have 'name' and 'email' columns")

        # line 1 is the header, so data starts at line 2
        for line_no, row in enumerate(reader, start=2):
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()

            if not name:
                skipped.append((line_no, "name is empty"))
            elif not EMAIL_RE.match(email):
                skipped.append((line_no, f"invalid email '{email}'"))
            else:
                valid.append((name, email))

    return valid, skipped


def insert_users(conn, users):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
        """
    )

    inserted = 0
    for user in users:
        cur = conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", user
        )
        inserted += cur.rowcount
    conn.commit()
    return inserted


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "users.csv"

    try:
        users, skipped = read_users(csv_path)
    except (OSError, ValueError) as err:
        print(f"Could not read {csv_path}: {err}")
        sys.exit(1)

    conn = sqlite3.connect(DB_FILE)
    try:
        inserted = insert_users(conn, users)
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    finally:
        conn.close()

    print(f"Rows read: {len(users) + len(skipped)}")
    print(f"Inserted:  {inserted}")
    print(f"Duplicate: {len(users) - inserted}")
    print(f"Skipped:   {len(skipped)}")
    for line_no, reason in skipped:
        print(f"  line {line_no}: {reason}")

    print("\nUsers in database:")
    for user_id, name, email in rows:
        print(f"  {user_id}. {name} <{email}>")


if __name__ == "__main__":
    main()
