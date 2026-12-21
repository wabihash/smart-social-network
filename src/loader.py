"""Data loading and cleaning, from CSV files or from the database.

Owner: Rebira

A "report" is a dict with this shape (keep it identical so main.py can print it):
    {
        "loaded":  int,                    # rows accepted
        "skipped": list[tuple[int, str]],  # (row_number, reason) for rejected rows
    }

For CSV files the row number is the real line number in the file: the header is
line 1 and the first data row is line 2. Completely empty lines (for example a
trailing newline) are not data, so they are ignored and not reported.
For database tables the row number is the row's `row_id` (dirty tables) or its
position in the result (clean tables).

How it is organised
-------------------
Both sources go through the SAME cleaning rules:

    CSV file  --_read_rows-------->  _clean_users / _clean_friendships  -->  (data, report)
    DB table  --_fetch_*_rows----->

so a rule is written once, and "dirty data gives the same result as clean data"
holds for CSV and for the database alike.

Database access
---------------
The *_db functions take an open DB-API connection (psycopg for Neon; sqlite3 in
the offline tests). If none is given they borrow the shared Neon connection from
src.database, which reads DATABASE_URL from the environment / .env. The password
is never written in this file.

Time:  O(n) for each loader, where n is the number of rows. Every check
       (id lookup, duplicate check) is a set/dict lookup, which is O(1) on
       average.  The database loaders add one SELECT per table.
Space: O(n) for the result plus the "seen" set / dict.
"""

import csv


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _read_rows(path):
    """Yield (line_number, row) for every non-empty data row after the header.

    utf-8-sig also handles files saved by Excel, which start with a hidden BOM.
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader, None)          # empty file: no header, no rows
        if header is None:
            return
        for row in reader:
            if not row:                      # blank line, skip silently
                continue
            yield reader.line_num, row


def _text(value):
    """Return a value as text; None (SQL NULL) becomes the empty string."""
    return "" if value is None else str(value)


def _parse_id(value):
    """Return value as an int, or None if it is not a whole number.

    Accepts text ("7", " 7 "), real integers (from a typed database column) and
    None (SQL NULL, which is never a valid id).
    """
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    try:
        return int(str(value).strip())
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Cleaning rules (shared by the CSV and the database loaders)
# ---------------------------------------------------------------------------

def _clean_users(rows):
    """Apply the user cleaning rules.

    rows: iterable of (row_number, [id, name]) in file / table order.

    Cleaning rules:
        - skip rows that do not have exactly 2 values
        - skip rows whose id is not an integer
        - skip rows with a blank / whitespace-only (or NULL) name
        - skip duplicate ids (keep the first one)
        - strip surrounding whitespace from names

    Returns (users, report) where users is dict[int, str].
    """
    users = {}
    skipped = []

    for row_no, row in rows:
        if len(row) != 2:
            skipped.append((row_no, f"expected 2 columns (id,name), got {len(row)}"))
            continue

        user_id = _parse_id(row[0])
        name = _text(row[1]).strip()

        if user_id is None:
            skipped.append((row_no, f"invalid id {_text(row[0]).strip()!r}"))
        elif not name:
            skipped.append((row_no, f"blank name for id {user_id}"))
        elif user_id in users:
            skipped.append((row_no, f"duplicate user id {user_id}"))
        else:
            users[user_id] = name

    return users, {"loaded": len(users), "skipped": skipped}


def _clean_friendships(rows, users):
    """Apply the friendship cleaning rules.

    rows:  iterable of (row_number, [id_a, id_b]).
    users: dict[int, str] of valid users (output of the user loader).

    Cleaning rules:
        - skip rows that do not have exactly 2 values
        - skip rows whose ids are not integers
        - skip self-links (id_a == id_b)
        - skip rows referencing an id not in `users`
        - skip duplicates, including reversed pairs (2,1 duplicates 1,2)

    Returns (friendships, report) where friendships is list[tuple[int, int]].
    """
    friendships = []
    seen = set()        # each pair stored smaller-id-first, so (2,1) == (1,2)
    skipped = []

    for row_no, row in rows:
        if len(row) != 2:
            skipped.append((row_no, f"expected 2 columns (id_a,id_b), got {len(row)}"))
            continue

        a = _parse_id(row[0])
        b = _parse_id(row[1])

        if a is None or b is None:
            skipped.append((row_no, f"invalid id in {_text(row[0]).strip()},{_text(row[1]).strip()}"))
        elif a == b:
            skipped.append((row_no, f"self-link {a},{b}"))
        elif a not in users or b not in users:
            unknown = a if a not in users else b
            skipped.append((row_no, f"unknown user id {unknown}"))
        else:
            key = (a, b) if a < b else (b, a)
            if key in seen:
                skipped.append((row_no, f"duplicate friendship {a},{b}"))
            else:
                seen.add(key)
                friendships.append((a, b))

    return friendships, {"loaded": len(friendships), "skipped": skipped}


# ---------------------------------------------------------------------------
# CSV loaders
# ---------------------------------------------------------------------------

def load_users(path):
    """Load users from a CSV file with header `id,name`.

    Returns:
        (users, report) where users is dict[int, str] (id -> name).

    Time: O(n) for n rows.
    """
    return _clean_users(_read_rows(path))


def load_friendships(path, users):
    """Load friendships from a CSV file with header `id_a,id_b`.

    Args:
        path:  path to the CSV file.
        users: dict[int, str] of valid users (output of load_users).

    Returns:
        (friendships, report) where friendships is list[tuple[int, int]].

    Time: O(n) for n rows.
    """
    return _clean_friendships(_read_rows(path), users)


# ---------------------------------------------------------------------------
# Database loaders
# ---------------------------------------------------------------------------
# Tables read (see db/schema.sql and db/dirty_schema.sql):
#   clean:  users(id, name)                friendships(user_id_1, user_id_2)
#   dirty:  dirty_users(row_id, id, name)  dirty_friendships(row_id, id_a, id_b)
# The dirty tables use TEXT columns on purpose, so bad values such as 'abc', ''
# or NULL can be stored and then reported by the cleaning step.

_USER_QUERIES = {
    False: "SELECT id, id, name FROM users ORDER BY id",
    True: "SELECT row_id, id, name FROM dirty_users ORDER BY row_id",
}
_FRIENDSHIP_QUERIES = {
    False: "SELECT user_id_1, user_id_2 FROM friendships ORDER BY user_id_1, user_id_2",
    True: "SELECT row_id, id_a, id_b FROM dirty_friendships ORDER BY row_id",
}


def _select(conn, sql):
    """Run one SELECT on a DB-API connection and return all rows."""
    cur = conn.cursor()
    try:
        cur.execute(sql)
        return cur.fetchall()
    finally:
        cur.close()


def _with_connection(conn, work):
    """Call work(conn), borrowing the shared Neon connection when conn is None."""
    if conn is not None:
        return work(conn)
    from src import database               # imported late: the CSV loaders need no database
    with database._connect() as shared:
        return work(shared)


def load_users_db(conn=None, dirty=False):
    """Load and clean users from the database.

    Args:
        conn:  an open DB-API connection, or None to use the shared Neon one.
        dirty: False reads `users`; True reads `dirty_users`.

    Returns:
        (users, report) exactly like load_users. In the report, the row number
        is the dirty table's row_id (for the clean table it is the user id).

    Time: O(n) for n rows (one SELECT, one pass).
    """
    sql = _USER_QUERIES[bool(dirty)]
    rows = _with_connection(conn, lambda c: _select(c, sql))
    return _clean_users((rid, [uid, name]) for rid, uid, name in rows)


def load_friendships_db(users, conn=None, dirty=False):
    """Load and clean friendships from the database.

    Args:
        users: dict[int, str] of valid users (output of load_users_db).
        conn:  an open DB-API connection, or None to use the shared Neon one.
        dirty: False reads `friendships`; True reads `dirty_friendships`.

    Returns:
        (friendships, report) exactly like load_friendships. In the report, the
        row number is the dirty table's row_id (for the clean table it is the
        position in the result, starting at 1).

    Time: O(n) for n rows (one SELECT, one pass).
    """
    sql = _FRIENDSHIP_QUERIES[bool(dirty)]
    rows = _with_connection(conn, lambda c: _select(c, sql))
    if dirty:
        numbered = ((rid, [a, b]) for rid, a, b in rows)
    else:
        numbered = ((pos, [a, b]) for pos, (a, b) in enumerate(rows, start=1))
    return _clean_friendships(numbered, users)


def load_network(conn=None, dirty=False):
    """Load users, then friendships, from the database in one call.

    Returns:
        (users, friendships, user_report, friendship_report)

    The result feeds straight into the existing modules: add every user and
    friendship to a Graph, every name to a Trie, then run BFS, mutual counts and
    merge sort as src/main.py does.

    Time: O(n + m) for n user rows and m friendship rows.
    """
    users, user_report = load_users_db(conn, dirty)
    friendships, friendship_report = load_friendships_db(users, conn, dirty)
    return users, friendships, user_report, friendship_report
