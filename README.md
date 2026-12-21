# Smart Social Network: Friend Recommendation System

A Python data-structures project with a Neon PostgreSQL persistence layer and two interfaces: a REST API and an interactive terminal menu. The original CSV demonstration remains available for testing and coursework.

## Requirements

- Python 3.10 or newer
- Packages in `requirements.txt`
- A Neon PostgreSQL database for persistent application data

Install dependencies from the project root:

```powershell
python -m pip install -r requirements.txt
```

## Configure Neon

1. Copy `.env.example` to `.env` in the project root.
2. Put your Neon connection URL in `.env` as `DATABASE_URL=...`.
3. In the Neon SQL Editor, run `db/schema.sql` to create/upgrade the application tables and indexes (`users`, `friendships`, `friend_requests`, and `notifications`). It is safe to rerun.
4. Run `db/seed.sql` if you want the five sample users, friendships, and example social-feature records. It is safe to rerun.

Never commit `.env`. Share the real connection URL with teammates privately; commit only `.env.example`.

## Run the application

Run from the folder containing `src`, `db`, and `data`:

```powershell
python -m src.main
```

The launcher offers:

1. **REST API:** Provides endpoints for listing users, retrieving user profiles, listing friends, and searching users by name prefix.
2. **Terminal database menu (Neon):** Provides interactive database operations.
3. **CSV demonstrations:** Runs the clean and dirty CSV examples.

## Tests

```powershell
python -m unittest discover -s tests -t .
```

The unit tests use CSV fixtures and mocked database connections, so they do not require a Neon connection. Any live database integration tests should use a separate test database/branch, never production data.

## Architecture

- `src/database.py`: Neon/PostgreSQL persistence and SQL operations.
- `src/main.py`: shared graph/recommendation helpers, launcher, and terminal database menu.
- `src/api.py`: FastAPI endpoints; uses Neon when launched from the main application, while its CSV helper mode remains available for tests.
- `src/graph.py`, `src/bfs.py`, `src/queue.py`, `src/mutual.py`, `src/merge_sort.py`, `src/trie.py`: existing hand-built DSA components.
- `src/loader.py` and `data/`: original CSV loading and cleaning workflow.
- `db/schema.sql`, `db/seed.sql`, `db/queries.sql`: database schema, optional sample records, and reference queries.
- `db/dirty_schema.sql`, `db/dirty_seed.sql`: separate permissive staging tables and intentionally messy sample rows for cleaning demonstrations; run schema before seed.
