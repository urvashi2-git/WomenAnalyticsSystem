"""Shared MySQL connection helper (reads settings from .env - no hardcoded passwords)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")


def get_engine():
    """Return a SQLAlchemy engine for the heranalytics database."""
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL

    password = os.getenv("DB_PASSWORD")
    if not password:
        raise SystemExit("DB_PASSWORD is not set. Copy .env.example to .env and fill it in.")
    url = URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "heranalytics"),
    )
    return create_engine(url)


if __name__ == "__main__":
    from sqlalchemy import text
    with get_engine().connect() as conn:
        print("Connected. Rows in crime_statistics:",
              conn.execute(text("SELECT COUNT(*) FROM crime_statistics")).scalar())
