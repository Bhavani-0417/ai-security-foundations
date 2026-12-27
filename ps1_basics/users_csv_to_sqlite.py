import csv
import re
import sqlite3
from pathlib import Path

REQUIRED_COLUMNS = {"name", "email"}
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
MAX_NAME_LEN = 120
MAX_EMAIL_LEN = 254


def validate_user_row(row: dict, line_no: int) -> tuple[dict[str, str] | None, str | None]:
    if None in row:
        return None, f"line {line_no}: unexpected extra columns"

    name = (row.get("name") or "").strip()
    email = (row.get("email") or "").strip().lower()

    if not name:
        return None, f"line {line_no}: missing name"
    if len(name) > MAX_NAME_LEN:
        return None, f"line {line_no}: name exceeds {MAX_NAME_LEN} characters"
    if not email:
        return None, f"line {line_no}: missing email"
    if len(email) > MAX_EMAIL_LEN or not EMAIL_PATTERN.fullmatch(email):
        return None, f"line {line_no}: invalid email {email!r}"

    return {"name": name, "email": email}, None


def load_users_from_csv(csv_path: Path) -> tuple[list[dict[str, str]], list[str], int]:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found at {csv_path}")

    valid: list[dict[str, str]] = []
    rejected: list[str] = []
    total_rows = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        if not headers:
            raise ValueError("CSV file is empty or missing a header row.")

        missing = REQUIRED_COLUMNS - set(headers)
        if missing:
            raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

        for line_no, row in enumerate(reader, start=2):
            total_rows += 1
            cleaned, error = validate_user_row(row, line_no)
            if error:
                rejected.append(error)
            else:
                valid.append(cleaned)

    return valid, rejected, total_rows


def init_db(connect: sqlite3.Connection) -> None:
    connect.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE
        )
        """
    )


def insert_users(
    connect: sqlite3.Connection, users: list[dict[str, str]]
) -> tuple[int, int]:
    inserted = 0
    duplicates = 0

    for user in users:
        cursor = connect.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            (user["name"], user["email"]),
        )
        if cursor.rowcount == 1:
            inserted += 1
        else:
            duplicates += 1

    connect.commit()
    return inserted, duplicates


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    csv_path = repo_root / "data" / "users.csv"
    db_path = repo_root / "db" / "users.db"

    valid_users, rejected, total_rows = load_users_from_csv(csv_path)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    connect = sqlite3.connect(db_path)
    try:
        init_db(connect)
        inserted, duplicates = insert_users(connect, valid_users)
        rows = connect.execute(
            "SELECT id, name, email FROM users ORDER BY id"
        ).fetchall()
    finally:
        connect.close()

    print(
        f"Rows read: {total_rows} | Valid: {len(valid_users)} | Rejected: {len(rejected)}"
    )
    for reason in rejected:
        print(f"  - Skipped {reason}")

    print(f"Inserted: {inserted} | Duplicates skipped: {duplicates}")
    print(f"\nSaved in SQLite ({len(rows)} rows):")
    for user_id, name, email in rows:
        print(f"{user_id}. {name} | {email}")


if __name__ == "__main__":
    main()