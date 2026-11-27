import sqlite3
import requests
from pathlib import Path

HERE = Path(__file__).parent          # the folder this .py file is in
URL = "https://openlibrary.org/search.json"
DB_FILE = HERE / "books.db"


def fetch_books(query, limit):
    try:
        response = requests.get(URL, params={"q": query, "limit": limit}, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Could not get data: {e}")
        raise SystemExit(1)

    data = response.json()
    return data.get("docs", [])


def clean_book(book):
    title = (book.get("title") or "").strip()
    if not title:
        return None

    author_list = book.get("author_name", [])
    if author_list:
        author = ", ".join(author_list)
    else:
        author = None

    year = book.get("first_publish_year")
    return (title, author, year)


def create_table(conn):
    conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT,
        publication_year INTEGER
    )
    """)
    conn.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS unique_book
    ON books (title, COALESCE(author, ''))
    """)


def save_books(conn, rows):
    inserted = 0
    skipped = 0

    for row in rows:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            row
        )
        if cursor.rowcount == 1:
            inserted += 1
        else:
            skipped += 1

    conn.commit()
    return inserted, skipped


def show_books(conn):
    rows = conn.execute("SELECT id, title, author, publication_year FROM books").fetchall()

    for row in rows:
        book_id = row[0]
        title = row[1]
        author = row[2]
        year = row[3]

        if author is None:
            author = "Unknown author"
        if year is None:
            year = "Unknown year"

        print(f"{book_id}. {title} | {author} | {year}")


def main():
    books = fetch_books("python", 5)

    rows = []
    for book in books:
        row = clean_book(book)
        if row is not None:
            rows.append(row)

    conn = sqlite3.connect(DB_FILE)
    try:
        create_table(conn)
        inserted, skipped = save_books(conn, rows)
        print(f"Fetched {len(books)} | inserted {inserted} | duplicates skipped {skipped}")
        show_books(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
