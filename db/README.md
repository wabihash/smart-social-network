# Neon PostgreSQL database

The Neon project contains a PostgreSQL database named `neondb`. The `production`
branch contains the core user/friendship tables and two social-feature tables:

- `users(id, name)` stores each user once.
- `friendships(user_id_1, user_id_2)` stores each undirected friendship once,
  with the smaller ID in `user_id_1` and the larger ID in `user_id_2`.
- `friend_requests(id, from_id, to_id, status, created_at)` stores directed
  requests with `pending`, `accepted`, or `declined` status.
- `notifications(id, user_id, message, read, created_at)` stores per-user
  notifications and whether each has been read.
- `users` also has nullable `email`, `password_hash`, `bio`, `photo` and
  `photo_type` columns. The password hash is never returned by the API; bio and
  photo limits are enforced by checks for new or updated rows.
- `notifications.actor_id` optionally identifies the user related to the event.

Foreign keys keep friendship endpoints valid. Check constraints reject blank
names, self-links, and non-canonical edge ordering. The composite primary key
prevents duplicate friendship pairs. Friend requests and notifications have
identity primary keys and user foreign keys. Requests reject self-requests and
unknown statuses, and a partial unique index permits only one pending request
between a pair of users at a time. Notifications reject blank or overlong
messages.

## Files

- `schema.sql`: table definitions, constraints and indexes. Safe to re-run on an
  existing database: it also adds the name-search index and the name-length
  check introduced later (see "Indexes and constraints" below).
- `seed.sql`: the eight-user demo dataset (users 6 to 8 are Abenet Kassa,
  Abigail Mekonnen and Abraham Desta; they have no friendships) and
  `data/friendships.csv`, plus examples for friend requests and notifications. Safe to rerun.
- `queries.sql`: examples for reading users, joining friendships, counting rows,
  calculating friend recommendations, and using the friend-request and notification tables.

## Connect the Python program

1. Install dependencies: `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`.
3. In Neon Console, open the `production` branch, choose `neondb`, and copy the
   connection string. Paste it as the value of `DATABASE_URL` in `.env`.
4. Keep `.env` private. Never commit or share it.
5. Apply files in this order: `schema.sql`, `dirty_schema.sql`, `seed.sql`,
   then `dirty_seed.sql`. Run them in the Neon SQL Editor or with `psql`.
   The demo password is given separately and is not stored in this repository.
6. To reset before a presentation, run `reset_demo.sql` then `seed.sql`.
7. Run `python -m src.main` from the project root (interactive database menu).

Recommendations load only the selected user's friends and their friendships
from PostgreSQL, then use the existing Python Graph, BFS, mutual-friend
counting and merge sort. The CSV demo modes remain unchanged and need no
database:

- `python -m src.main --demo`
- `python -m src.main --demo --dirty`

## Indexes and constraints

| Object | Purpose |
|---|---|
| `friendships_pkey (user_id_1, user_id_2)` | duplicate protection; fast "friends where I am user_id_1" |
| `friendships_user_id_2_idx (user_id_2)` | fast "friends where I am user_id_2" |
| `users_name_lower_prefix_idx (lower(name) text_pattern_ops)` | case-insensitive name-prefix search (`lower(name) LIKE 'ab%'`) |
| `users_name_max_length` (200 chars, `NOT VALID`) | applies to new/updated names; never fails on existing rows |
| `friend_requests_valid_status` | limits status to pending, accepted, or declined |
| `friend_requests_one_pending_per_pair_idx` | prevents duplicate/opposing pending requests |
| `friend_requests_recipient_status_created_idx` | speeds incoming-request/status views |
| `notifications_unread_user_created_idx` | speeds unread notification views |

The application queries look up friends in both columns with two index lookups
(`UNION ALL`) rather than `user_id_1 = x OR user_id_2 = x`, which PostgreSQL
cannot index well. The code still works if you skip the schema upgrade; the
name search is just slower on very large tables.

## Connection behaviour

`src/database.py` keeps one connection open per run (a new TLS connection to
Neon for every menu action is slow), checks it after 30 idle seconds (Neon
closes idle connections when the compute suspends), uses a 10-second connect
timeout, and retries once on network-level failures. Set
`DB_REUSE_CONNECTION=0` to open a fresh connection per call instead. Prepared
statements are disabled so the pooled Neon connection string works.

## Database tests

`tests/test_database.py` runs offline checks by default. To also run the
integration tests, create a **separate** Neon branch/database whose name
contains `test` and run:

    TEST_DATABASE_URL=postgresql://USER:PASSWORD@HOST/neondb_test \
        python -m unittest discover -s tests -t . -v

The tests apply `schema.sql` and delete all rows in that database, so they
refuse to run unless its name contains `test`. They never use `DATABASE_URL`.

Use the direct Neon connection string for schema migrations. The normal app can
use the pooled connection string; for this small local coursework program, the
standard connection string copied from Neon works as well.
