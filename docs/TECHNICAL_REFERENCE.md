# Technical reference

Smart Social Network: friend recommendation system. This page lists what each part is and where to find it. It follows section 17 of the design plan.

## 1. Database tables

Real tables (`db/schema.sql`, sample data in `db/seed.sql`):

| Table | Columns | Rules |
|---|---|---|
| `users` | `id` INTEGER PK, `name` TEXT, `email`, `password_hash`, `bio`, `photo` BYTEA, `photo_type` | name cannot be blank, max 200 characters; bio max 300; photo max 300 KB, JPEG or PNG |
| `friendships` | `user_id_1`, `user_id_2` INTEGER | both must be users; no self-links; smaller id first; each pair stored once |
| `friend_requests` | `id`, `from_id`, `to_id`, `status`, `created_at` | status is pending, accepted or declined |
| `notifications` | `id`, `user_id`, `message`, `read`, `created_at` | one row per event shown on screen 11 |
| `dismissed` | `user_id`, `dismissed_id` | suggestions a member hid (screen 13) |

Passwords are stored only as PBKDF2 hashes (`src/password_utils.py`).

Dirty tables (`db/dirty_schema.sql`, data in `db/dirty_seed.sql`). They hold the deliberately bad rows used by the cleaning report. All columns are TEXT and unconstrained, so bad values can be stored:

| Table | Columns |
|---|---|
| `dirty_users` | `row_id` SERIAL PK, `id` TEXT, `name` TEXT |
| `dirty_friendships` | `row_id` SERIAL PK, `id_a` TEXT, `id_b` TEXT |

The dirty seed has 6 user rows (one blank name) and 10 friendship rows (one duplicate, one reversed duplicate, one self-link, two unknown users).

Run order on a new database: `schema.sql`, `seed.sql`, `dirty_schema.sql`, `dirty_seed.sql`. All four can be re-run safely.

## 2. Modules

| Module | Role |
|---|---|
| `src/database.py` | Connection to Neon and all reads and writes |
| `src/loader.py` | Reads rows (CSV or database) and cleans them |
| `src/graph.py` | Adjacency list: `dict[int, set[int]]` |
| `src/queue.py`, `src/bfs.py` | Linked-list queue and BFS to depth 2 |
| `src/mutual.py` | Mutual friend counts for the candidates |
| `src/merge_sort.py` | Ranking and top N |
| `src/trie.py` | Name search by prefix |
| `src/main.py` | Command-line pipeline and terminal menu |
| `src/api.py` | FastAPI endpoints used by the screens (section 8) |
| `src/password_utils.py` | PBKDF2 password hashing |
| `src/reset_demo.py` | Puts the demo data back to the start (`python -m src.reset_demo`) |
| `benchmarks/bench_all.py` | Timing of every operation at growing sizes, and at a growing number of friends per user, next to the growth Big-O predicts (screen 17) |
| `frontend/` | React screens (section 5) |

Speed on Neon: `src/database.py` keeps the results of read-only queries for 10 seconds (`SSN_CACHE_SECONDS`) and empties that memory on every write, so a screen always shows its own changes. While the API runs it also sends Neon a tiny query every 4 minutes (`SSN_KEEP_AWAKE_SECONDS`) so the database does not fall asleep.

## 3. The loader (`src/loader.py`)

Two sources, one set of cleaning rules:

```
CSV file  --> _read_rows ------\
                                >--> _clean_users / _clean_friendships --> (data, report)
DB table  --> _select ---------/
```

| Function | Reads | Returns |
|---|---|---|
| `load_users(path)` | CSV `id,name` | `(users, report)` |
| `load_friendships(path, users)` | CSV `id_a,id_b` | `(friendships, report)` |
| `load_users_db(conn=None, dirty=False)` | `users` or `dirty_users` | `(users, report)` |
| `load_friendships_db(users, conn=None, dirty=False)` | `friendships` or `dirty_friendships` | `(friendships, report)` |
| `load_network(conn=None, dirty=False)` | both tables | `(users, friendships, user_report, friendship_report)` |

`users` is `dict[int, str]`, `friendships` is `list[tuple[int, int]]`, and a report is `{"loaded": int, "skipped": [(row_number, reason)]}`. For a CSV the row number is the line number; for a database table it is `row_id` (clean tables have no `row_id`, so users use their id and friendships use their position).

`conn` is an open DB-API connection. If it is `None`, the loader borrows the shared Neon connection from `src.database`, which reads `DATABASE_URL`.

Cleaning rules:

| Check | Applies to | Report reason |
|---|---|---|
| wrong number of values | both | `expected 2 columns ...` |
| id is not a whole number (text, empty, NULL) | both | `invalid id ...` |
| blank, whitespace-only or NULL name | users | `blank name for id N` |
| id seen before (first one is kept) | users | `duplicate user id N` |
| both ids equal | friendships | `self-link A,B` |
| an id is not in the loaded users | friendships | `unknown user id N` |
| same pair already seen, in either order | friendships | `duplicate friendship A,B` |

How it works: a dict of users and a set of pairs, each pair stored smaller id first, so `(2, 1)` and `(1, 2)` are the same key. Each row is checked once with O(1) lookups.

Complexity: O(n) time for n rows, O(n) space. `load_network` is O(n + m) for n user rows and m friendship rows.

## 4. Algorithms and where they appear

| Algorithm | Module | Shown on |
|---|---|---|
| Cleaning checks (set lookups) | `src/loader.py` | Cleaning report (screen 16) |
| BFS to depth 2 | `src/bfs.py` | Suggestions (04, 05), Why suggested (07, 08) |
| Hash table of mutual counts | `src/mutual.py` | Suggestions (04, 05) |
| Merge sort | `src/merge_sort.py` | Order of the suggestions |
| Trie | `src/trie.py` | Search (06) |
| Adjacency list | `src/graph.py` | My friends (09), My network (12) |
| Queue | `src/queue.py` | BFS order, friend requests (10) |
| All of the above, timed | `benchmarks/bench_all.py` | Performance (17) |

The Big-O of every operation is in the complexity analysis chapter (design plan, section 12).

## 5. Screens

The screens are a React app in `frontend/` (React 18 and Vite). Each screen has its own file in `frontend/src/screens/`, and every call to the API is in `frontend/src/api.js`. The address shows the screen number, for example `#07/4` is "Why suggested" for member 4.

| No. | Screen | File | API it calls |
|---|---|---|---|
| 01 | Welcome | `AuthScreens.jsx` | none |
| 02 | Sign up | `AuthScreens.jsx` | `POST /auth/signup` |
| 03 | Log in | `AuthScreens.jsx` | `POST /auth/login` |
| 04 | Home | `HomeScreen.jsx` | suggestions, friend requests, notifications |
| 05 | Ranked suggestions | `SuggestionsScreen.jsx` | `GET /users/{id}/suggestions`, `POST /dismissed` |
| 06 | Search | `SearchScreen.jsx` | `GET /users/search` |
| 07 | Why suggested | `WhySuggestedScreen.jsx` | `GET /why-suggested` |
| 08 | Suggestion detail (mutual friends) | `MutualFriendsScreen.jsx` | `GET /why-suggested` |
| 09 | My friends | `FriendsScreen.jsx` | `GET/POST/DELETE /users/{id}/friends` |
| 10 | Friend requests | `RequestsScreen.jsx` | `/friend-requests` |
| 11 | Notifications | `NotificationsScreen.jsx` | `/users/{id}/notifications` |
| 12 | My network | `NetworkScreen.jsx` | `GET /users/{id}/network` |
| 13 | Dismissed | `DismissedScreen.jsx` | `GET/DELETE /dismissed` |
| 14 | Edit profile | `EditProfileScreen.jsx` | `PUT /users/{id}`, `/users/{id}/photo` |
| 15 | Settings | `SettingsScreen.jsx` | none |
| 16 | Load data (cleaning report) | `CleaningReportScreen.jsx` | `GET /cleaning-report` |
| 17 | Performance | `PerformanceScreen.jsx` | `GET /benchmark`, `GET /benchmark/friends` |

Shared parts are in `frontend/src/components/`: `Layout.jsx` has the full-screen layout: a menu on the left that links to every screen and marks the open one, and the screen itself on the right. Screens 01, 02, 03 and 16 can be opened without logging in; the others send you to Log in first.

## 6. Tests

One file per module in `tests/`. The loader has two files: `tests/test_loader.py` (CSV) and `tests/test_loader_db.py` (database loaders, run offline against an in-memory SQLite database with the same tables). The API tests (`test_api.py`, `test_phase4_api.py`) run against fake data, so no database is needed.

| Suite | Command | Count |
|---|---|---|
| Python | `python -m unittest discover -s tests -t .` | 199 tests |
| Frontend helpers | `cd frontend` then `npm test` | 17 tests |
| End to end (real browser, needs API, screens and `DEMO_PASSWORD`) | `cd frontend` then `npm run e2e` | 17 steps |

The end-to-end test walks through every screen from 01 to 17 in a real browser, including the menu on the left, and fails if any screen throws an error.

## 7. Running against the database

```
pip install -r requirements.txt
cp .env.example .env          # then paste your Neon connection string as DATABASE_URL
```

`.env` is in `.gitignore`. Never commit it and never paste the connection string into a file in the repo.

```python
from src.loader import load_network

users, friendships, user_report, friendship_report = load_network()               # clean tables
users, friendships, user_report, friendship_report = load_network(dirty=True)     # dirty tables
```

## 8. API endpoints

The full list, with the screen each endpoint serves, is in the README ("API endpoints"). While the API runs, http://localhost:8000/docs shows every endpoint and lets you try it.
