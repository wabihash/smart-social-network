"""Reset the demo data: run db/reset_demo.sql, then db/seed.sql.

    .venv\\Scripts\\python -m src.reset_demo

Uses the same DATABASE_URL as the API (environment variable or local .env).
Both files run in one transaction, so a failure leaves the data unchanged.
A running API shows the fresh data within 10 seconds (its read cache).
"""
import os

from src import database

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ("reset_demo.sql", "seed.sql")


def main() -> None:
    with database._connect() as conn:
        for name in FILES:
            with open(os.path.join(ROOT, "db", name), encoding="utf-8") as handle:
                conn.execute(handle.read())
            print(f"Ran db/{name}")
        users = conn.execute("SELECT count(*) FROM public.users").fetchone()[0]
    print(f"Done: {users} users. Abel's suggestions should be Selam Bekele (2), then Dawit Alemu (1).")


if __name__ == "__main__":
    main()
