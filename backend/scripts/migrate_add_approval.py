"""
SQLite migration helper: add approval columns to users table if missing.

This project currently uses SQLAlchemy create_all() without Alembic migrations.
For existing SQLite DBs, new columns won't appear automatically, so we do a safe
ALTER TABLE when needed.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path


def column_exists(conn: sqlite3.Connection, table: str, column: str) -> bool:
    cur = conn.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cur.fetchall()]
    return column in cols


def main() -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    # default DB path used by backend/.env is usually sqlite:///./medassist.db (backend cwd)
    db_path = backend_dir / "medassist.db"
    if not db_path.exists():
        print(f"Database not found at {db_path}. Nothing to migrate.")
        return

    conn = sqlite3.connect(str(db_path))
    try:
        if not column_exists(conn, "users", "is_approved"):
            conn.execute("ALTER TABLE users ADD COLUMN is_approved BOOLEAN DEFAULT 0")
            print("Added users.is_approved")
        if not column_exists(conn, "users", "approved_at"):
            conn.execute("ALTER TABLE users ADD COLUMN approved_at DATETIME NULL")
            print("Added users.approved_at")
        if not column_exists(conn, "users", "approved_by"):
            conn.execute("ALTER TABLE users ADD COLUMN approved_by INTEGER NULL")
            print("Added users.approved_by")

        conn.commit()
        print("Migration completed.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

