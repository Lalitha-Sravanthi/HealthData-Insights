
from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "healthcare.db"
SQL_PATH = BASE_DIR / "sql" / "analytics.sql"


def run_query(query, params=None):
    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run the ETL pipeline first."
        )

    # Open the database in read-only mode
    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    try:
        return pd.read_sql_query(
            query, conn, params=params
        )
    finally:
        conn.close()


def main():
    sql_text = SQL_PATH.read_text(encoding="utf-8")

    queries = [
        query.strip()
        for query in sql_text.split(";")
        if query.strip()
    ]

    print("\n" + "=" * 65)
    print("HEALTHDATA INSIGHTS - SQL ANALYTICS")
    print("=" * 65)

    for index, query in enumerate(queries, start=1):
        print("\n" + "-" * 65)
        print(f"QUERY {index}")

        title = query.splitlines()[0]
        print(title.replace("--", "").strip())

        print("-" * 65)

        result = run_query(query)

        print(
            result.head(15).to_string(index=False)
        )

        if len(result) > 15:
            print(
                f"\nShowing 15 of {len(result)} rows."
            )

    print("\n" + "=" * 65)
    print("ALL SQL QUERIES EXECUTED SUCCESSFULLY")
    print("=" * 65)


if __name__ == "__main__":
    main()