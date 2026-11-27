import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
CSV_FILE = HERE / "users.csv"
DB_FILE = HERE / "users.db"


def is_valid_email(email):
    if " " in email:
        return False
    parts = email.split("@")
    if len(parts) != 2:
        return False
    local = parts[0]
    domain = parts[1]
    if local == "":
        return False
    if "." not in domain:
        return False
    if domain.startswith(".") or domain.endswith("."):
        return False
    return True


def read_users(path):
    users = []
    problems = []
    seen = set()

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        # check the header once, before reading any rows
        headers = [h.strip().lower() for h in (reader.fieldnames or [])]
        for column in ["name", "email"]:
            if column not in headers:
                print(f"CSV missing column: {column}")
                raise SystemExit(1)

        for line_number, row in enumerate(reader, start=2):
            # make keys lowercase and values stripped, so "Name " and "name" both work
            clean_row = {}
            for key, value in row.items():
                if key is None:
                    continue  # extra values with no header
                clean_row[key.strip().lower()] = (value or "").strip()

            name = clean_row.get("name", "")
            email = clean_row.get("email", "").lower()

            if name == "":
                problems.append(f"line {line_number}: missing name")
            elif not is_valid_email(email):
                problems.append(f"line {line_number}: invalid email '{email}'")
            elif email in seen:
                problems.append(f"line {line_number}: duplicate email '{email}'")
            else:
                seen.add(email)
                users.append((name, email))

    return users, problems


def save_users(conn, users):
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
    """)

    inserted = 0
    skipped = 0
    for user in users:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            user
        )
        if cursor.rowcount == 1:
            inserted += 1
        else:
            skipped += 1

    conn.commit()
    return inserted, skipped


def main():
    try:
        users, problems = read_users(CSV_FILE)
    except FileNotFoundError:
        print(f"File not found: {CSV_FILE}")
        raise SystemExit(1)

    for problem in problems:
        print(problem)

    conn = sqlite3.connect(DB_FILE)
    try:
        inserted, already = save_users(conn, users)
    finally:
        conn.close()

    rows_read = len(users) + len(problems)
    print(f"Rows read {rows_read} | inserted {inserted} | already in DB {already} | rejected {len(problems)}")


if __name__ == "__main__":
    main()
