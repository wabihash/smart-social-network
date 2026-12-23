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
3. In the Neon SQL Editor (or with `psql`), run these files in order: `db/schema.sql`, `db/dirty_schema.sql`, `db/seed.sql`, `db/dirty_seed.sql`. All are safe to rerun.
4. The seed has eight demo users (`abel@example.com` ... `abraham@example.com`). Their shared demo password is given separately and is not stored in the repository.
5. To reset the demo before a presentation, run `.venv\Scripts\python -m src.reset_demo` (or run `db/reset_demo.sql`, then `db/seed.sql`, in the Neon SQL editor).

Never commit `.env`. Share the real connection URL with teammates privately; commit only `.env.example`.

## Run the app (API + screens)

Both parts must run at the same time, each in its own terminal, from the project root.

1. Backend API (needs `DATABASE_URL`):

   ```powershell
   .venv\Scripts\python -m uvicorn src.api:app --reload --port 8000
   ```

   Check it at http://localhost:8000/health. The interactive endpoint list is at http://localhost:8000/docs.

2. React screens:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

   Open http://localhost:5173. If every screen says "Failed to fetch", the API in step 1 is not running.

### Speed on Neon

Every database query travels to Neon and back, which can take a few hundred milliseconds. The API therefore keeps the results of read-only queries in memory for 10 seconds (`SSN_CACHE_SECONDS`, set it to `0` to turn this off). Any change made through the API (sign up, add friend, accept, dismiss, photo...) empties that memory at once, so the screens always show their own changes immediately. A change made outside the API, such as a reset in the Neon SQL editor, shows up within 10 seconds, or straight away if you restart the API.

Neon puts the database to sleep after about 5 minutes without queries, and waking it takes 10 seconds or more. So while the API runs, it sends Neon one tiny query at start-up and then every 4 minutes (`SSN_KEEP_AWAKE_SECONDS`, `0` turns it off). Start the API a minute before presenting and the first click is already fast.

## How to use the app

This part is for anyone trying the app, no programming needed. Start the API and the screens first (see "Run the app" above), then open http://localhost:5173.

1. **Log in or sign up.** On the Welcome screen, choose *Log in* and use a demo account such as `abel@example.com` with the shared demo password. Or choose *Sign up* to make your own account with a name, email and password.
2. **Home** shows your newest suggestions, friend requests and notifications.
3. **Suggestions** lists people you may know, best match first. The number is how many friends you share. Tap *Add* to send a friend request, or *Dismiss* to hide someone, which also cancels a request you sent them (you can undo the dismissal, and find them later under *Dismissed*).
4. **Why suggested?** Tap a suggestion to see the friends you share and the path that links you.
5. **Search** finds people as you type the start of their name, for example "Ab".
6. **Friends and requests.** *My friends* lists your friends (use *…* to remove one). *Friend requests* lets you accept or decline. *Notifications* tells you when someone added or accepted you.
7. **My network** draws you, your friends (solid lines) and people two steps away (dashed lines).
8. **Edit profile** changes your bio and photo. *Settings* and the bottom of the menu have *Log out*.
9. **The menu on the left** is always there and reaches every screen, including *Load data*, which shows how messy data was cleaned, and *Performance*, where *Run benchmark* times each algorithm as the network grows, and *Run friends test* times them again as people get more friends. Each result shows how much the time should grow in theory (Big-O), how much it really grew, and whether the two agree.

To put the demo data back to the start, run `.venv\Scripts\python -m src.reset_demo`.

## API endpoints

| Method | Path | Screen | Notes |
| --- | --- | --- | --- |
| POST | `/auth/signup` | 02 | `{name, email, password}`; 409 if the email exists |
| POST | `/auth/login` | 03 | `{email, password}`; 401 "Wrong email or password" |
| GET / PUT | `/users/{id}` | 14 | profile `{name, bio, email}`; never returns the password hash |
| PUT / GET / DELETE | `/users/{id}/photo` | 14 | JPEG or PNG data URL, at most 300 KB |
| GET | `/users/{id}/suggestions` | 04, 05 | BFS depth 2, mutual counts, merge sort; dismissed people removed |
| POST / DELETE | `/dismissed`, `/dismissed/{id}/{dismissed_id}` | 05, 13 | dismiss and undo |
| GET | `/dismissed?user_id=` | 13 | with mutual counts |
| GET | `/users/search?prefix=&user_id=` | 06 | answered from the Trie; relation and mutual per person |
| GET | `/why-suggested?user_id=&candidate_id=` | 07, 08 | BFS path and shared friends |
| GET | `/users/{id}/friends` | 04, 09 | with mutual counts |
| POST / DELETE | `/users/{id}/friends/{friend_id}` | 09 | direct add and remove |
| POST | `/friend-requests` | 04, 05, 06, 07 | sends a request and a notification |
| GET | `/users/{id}/friend-requests` | 10 | received and sent, in queue order |
| PUT | `/friend-requests/{request_id}` | 10 | `{status: accepted or declined}` |
| GET | `/users/{id}/notifications` | 11 | newest first, with unread count |
| PUT | `/users/{id}/notifications/read-all` | 11 | |
| GET | `/users/{id}/network` | 12 | nodes, edges, friends and candidates from the Graph |
| GET | `/cleaning-report` | 16 | dirty tables, skipped rows and summary counts |
| GET | `/benchmark?sizes=100,1000,5000,10000` | 17 | times each algorithm on random networks of those sizes (no database) |
| GET | `/benchmark/friends` | 17 | second test: 10,000 users with 10, 50 and 100 friends each (no database) |

## Run the terminal menu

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

Frontend tests (screen list, routes, helpers, and that every screen uses the live API):

```powershell
cd frontend
npm test
```

### End-to-end test (the whole demo in a real browser)

`frontend/e2e/demo.e2e.mjs` runs the demo from the build plan against the real API, the real database and the real screens: cleaning report, sign up, log in, edit profile and photo, suggestions, dismiss and undo, why suggested, search, my network, my friends, friend requests, notifications, performance and the menu on the left. It changes the data, so reset the database before every run.

One-time setup, in `frontend/`:

```powershell
npm install --no-save playwright
npx playwright install chromium
```

Each run:

1. Reset the data: `.venv\Scripts\python -m src.reset_demo` from the repo root (or run `db/reset_demo.sql`, then `db/seed.sql`, in the Neon SQL editor). The API keeps reads in memory for up to 10 seconds, so the test waits up to 20 seconds for the reset to show.
2. Start the API (port 8000) and `npm run dev` (port 5173) as in "Run the app".
3. In `frontend/`, set the demo users' password for this terminal only and run the test:

```powershell
$env:DEMO_PASSWORD = "<demo password>"
npm run e2e
```

The password is never written into the repo. Run it on a test copy of the data, never on real users.

## Architecture

- `src/database.py`: Neon/PostgreSQL persistence and SQL operations.
- `src/main.py`: shared graph/recommendation helpers, launcher, and terminal database menu.
- `src/api.py`: FastAPI endpoints; uses Neon when launched from the main application, while its CSV helper mode remains available for tests.
- `src/graph.py`, `src/bfs.py`, `src/queue.py`, `src/mutual.py`, `src/merge_sort.py`, `src/trie.py`: existing hand-built DSA components.
- `src/loader.py` and `data/`: original CSV loading and cleaning workflow.
- `db/schema.sql`, `db/seed.sql`, `db/queries.sql`: database schema, optional sample records, and reference queries.
- `db/dirty_schema.sql`, `db/dirty_seed.sql`: separate permissive staging tables and intentionally messy sample rows for cleaning demonstrations; run schema before seed.
