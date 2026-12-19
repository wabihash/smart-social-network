# Smart Social Network: Friend Recommendation System

A Python data-structures project with a Neon PostgreSQL persistence layer and two interfaces: a Tkinter GUI and an interactive terminal menu. The original CSV demonstration remains available for testing and coursework.

## Requirements

- Python 3.10 or newer
- Tkinter (usually included with standard Python on Windows)
- Packages in `requirements.txt`
- A Neon PostgreSQL database for the GUI's live-data mode and terminal database menu

Install dependencies from the project root:

```powershell
python -m pip install -r requirements.txt
```

## Configure Neon

1. Copy `.env.example` to `.env` in the project root.
2. Put your Neon connection URL in `.env` as `DATABASE_URL=...`.
3. In the Neon SQL Editor, run `db/schema.sql` once to create/upgrade the tables and indexes.
4. Run `db/seed.sql` if you want the five sample users and sample friendships. It is safe to rerun and skips existing IDs/pairs.

Never commit `.env`. Share the real connection URL with teammates privately; commit only `.env.example`.

## Run the application

Run from the folder containing `src`, `db`, and `data`:

```powershell
python -m src.main
```

The launcher offers:

1. **GUI (Neon):** Opens the Tkinter recommendation and prefix-search interface using records loaded from Neon.
2. **Terminal database menu (Neon):** User CRUD, paginated user/friendship browsing, prefix search, add/remove friendships, friend counts, friendship checks, mutual friends, recommendations, network analytics, CSV import/export, and connection status.
3. **CSV demonstration:** Runs the original clean CSV example.
4. **Dirty CSV demonstration:** Runs the original dirty-data cleaning example.

You can also launch a mode directly:

```powershell
python -m src.main --gui
python -m src.main --menu
python -m src.main --demo
python -m src.main --dirty
```

The GUI and terminal menu both use the same Neon database. The GUI loads the current users and friendships when it opens; reopen it after database changes to refresh its in-memory graph and Trie.

## Tests

```powershell
python -m unittest discover -s tests -t .
```

The unit tests use CSV fixtures and mocked database connections, so they do not require a Neon connection. Any live database integration tests should use a separate test database/branch, never production data.

## Architecture

- `src/database.py`: Neon/PostgreSQL persistence and SQL operations.
- `src/main.py`: shared graph/recommendation helpers, launcher, and terminal database menu.
- `src/gui.py`: Tkinter interface; uses Neon when launched from the main application, while its CSV helper mode remains available for tests.
- `src/graph.py`, `src/bfs.py`, `src/queue.py`, `src/mutual.py`, `src/merge_sort.py`, `src/trie.py`: existing hand-built DSA components.
- `src/loader.py` and `data/`: original CSV loading and cleaning workflow.
- `db/schema.sql`, `db/seed.sql`, `db/queries.sql`: database schema, optional sample records, and reference queries.
