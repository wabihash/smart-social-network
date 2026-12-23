"""PostgreSQL data access for the Smart Social Network.

The Graph/BFS/Trie/merge-sort algorithms stay in their existing modules.
This module handles persistence in Neon PostgreSQL.

Public function names, signatures and return shapes are stable: ``main.py``
and the algorithm modules depend on them. Internally this module:

* reuses one connection per process (set DB_REUSE_CONNECTION=0 to disable),
  because opening a new TLS connection to Neon for every menu action is slow;
* sets a connect timeout and retries once on network-level failures, so a
  suspended Neon compute does not hang the menu forever;
* validates input in Python and turns raw constraint errors into readable
  ``ValueError`` messages;
* writes degree/friend queries so PostgreSQL can use the friendship indexes
  (``a = x OR b = x`` joins cannot), see db/schema.sql;
* keeps all values parameterised (no string-built SQL anywhere);
* keeps the results of read-only queries in memory for a few seconds
  (SSN_CACHE_SECONDS, default 10; 0 turns it off). Neon is far away, so each
  query costs a network round trip; the screens ask for the same data on
  almost every click. Any write through this module empties the cache at
  once, so the app never shows its own stale data. Changes made outside the
  API (for example a reset in the Neon SQL editor) show up within
  SSN_CACHE_SECONDS.
"""

import atexit
import contextvars
import copy
import functools
import os
import threading
import time
from typing import Optional

INT_MIN, INT_MAX = -(2 ** 31), 2 ** 31 - 1   # PostgreSQL INTEGER range
MAX_NAME_LENGTH = 200
CONNECT_TIMEOUT_SECONDS = 10
_PING_AFTER_SECONDS = 30   # re-check a reused connection after this much idle time

# Reused-connection state (see _connect).
_conn = None
_conn_url = None
_last_used = 0.0
_dotenv_loaded = False
_session_lock = threading.RLock()


# ---------------------------------------------------------------------------
# Connection handling
# ---------------------------------------------------------------------------

def _database_url() -> str:
    global _dotenv_loaded
    try:
        from dotenv import load_dotenv
    except ImportError as exc:
        raise RuntimeError(
            "Database dependencies are missing. Run: pip install -r requirements.txt"
        ) from exc
    if not _dotenv_loaded:
        load_dotenv()
        _dotenv_loaded = True
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example to .env and add your Neon connection string."
        )
    return database_url


def _open_connection(database_url: str):
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError(
            "Database dependencies are missing. Run: pip install -r requirements.txt"
        ) from exc

    kwargs = {"prepare_threshold": None}   # safe with Neon's pooled (pgbouncer) endpoint
    if "connect_timeout" not in database_url:
        kwargs["connect_timeout"] = CONNECT_TIMEOUT_SECONDS
    try:
        return psycopg.connect(database_url, **kwargs)
    except psycopg.OperationalError as exc:
        # Retry once, but only for network-level failures (no SQLSTATE), e.g. a
        # Neon compute that is still waking up. Wrong passwords etc. fail fast.
        if getattr(exc, "sqlstate", None) is not None:
            raise
        time.sleep(1)
        return psycopg.connect(database_url, **kwargs)


def _discard_connection() -> None:
    global _conn
    conn, _conn = _conn, None
    if conn is not None:
        try:
            conn.close()
        except Exception:
            pass


class _Session:
    """Context manager over the shared connection: commit on success, roll back on error.

    Mirrors ``with psycopg.connect(...) as conn`` (transaction per block) but
    keeps the connection open for the next call.
    """

    def __enter__(self):
        _session_lock.acquire()   # the shared connection serves one block at a time
        try:
            return self._enter()
        except BaseException:
            _session_lock.release()
            raise

    def _enter(self):
        global _conn, _conn_url, _last_used
        self.read_only = False
        url = _database_url()
        if _conn is not None and (_conn.closed or _conn.broken or url != _conn_url):
            _discard_connection()
        if _conn is not None and time.monotonic() - _last_used > _PING_AFTER_SECONDS:
            try:                       # Neon drops idle connections when compute suspends
                _conn.execute("SELECT 1")
                _conn.commit()
            except Exception:
                _discard_connection()
        if _conn is None:
            _conn = _open_connection(url)
            _conn_url = url
        if _inside_cached_read.get():
            # A plain SELECT needs no BEGIN/COMMIT: autocommit saves two
            # network round trips to Neon per read.
            _conn.autocommit = True
            self.read_only = True
        _last_used = time.monotonic()
        return _conn

    def __exit__(self, exc_type, exc, tb):
        global _last_used
        try:
            if self.read_only:
                _conn.autocommit = False
            elif exc_type is None:
                _conn.commit()
            else:
                _conn.rollback()
        except Exception:
            _discard_connection()
        finally:
            _last_used = time.monotonic()
            _session_lock.release()
        return False


# ---------------------------------------------------------------------------
# Short read cache (see the module docstring)
# ---------------------------------------------------------------------------

_cache = {}
_cache_lock = threading.Lock()
_cache_generation = 0
_inside_cached_read = contextvars.ContextVar("_inside_cached_read", default=False)


def _cache_seconds() -> float:
    try:
        return float(os.getenv("SSN_CACHE_SECONDS", "10"))
    except ValueError:
        return 10.0


def clear_cache() -> None:
    """Forget every cached read. Called automatically before any write."""
    global _cache_generation
    with _cache_lock:
        _cache.clear()
        _cache_generation += 1


def _cached_read(function):
    """Remember a read-only query's result for SSN_CACHE_SECONDS."""
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        seconds = _cache_seconds()
        if seconds <= 0:
            return function(*args, **kwargs)
        key = (function.__name__, args, tuple(sorted(kwargs.items())))
        now = time.monotonic()
        with _cache_lock:
            hit = _cache.get(key)
            generation = _cache_generation
        if hit is not None and now - hit[0] < seconds:
            return copy.deepcopy(hit[1])
        token = _inside_cached_read.set(True)
        try:
            value = function(*args, **kwargs)
        finally:
            _inside_cached_read.reset(token)
        with _cache_lock:
            if generation == _cache_generation:   # no write happened meanwhile
                _cache[key] = (now, value)
        return copy.deepcopy(value)
    return wrapper


def _connect():
    """Return a context manager yielding a PostgreSQL connection (DATABASE_URL from .env).

    Use as ``with _connect() as conn:``; the block is one transaction.
    Anything that is not a cached read may write, so it empties the cache.
    """
    if not _inside_cached_read.get():
        clear_cache()
    if os.getenv("DB_REUSE_CONNECTION", "1").strip().lower() in {"0", "false", "no", "off"}:
        return _open_connection(_database_url())   # psycopg connection: closes on exit
    return _Session()


def close_connection() -> None:
    """Close the shared connection (safe to call any time; reopened on next use)."""
    _discard_connection()


atexit.register(close_connection)


# ---------------------------------------------------------------------------
# Validation / error helpers
# ---------------------------------------------------------------------------

def _check_id(value, label: str = "User ID") -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be a whole number.")
    if not INT_MIN <= value <= INT_MAX:
        raise ValueError(f"{label} {value} is outside the supported range.")
    return value


def _clean_name(name) -> str:
    if not isinstance(name, str):
        raise ValueError("Name must be text.")
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Name cannot be blank.")
    if "\x00" in cleaned:
        raise ValueError("Name cannot contain NUL characters.")
    if len(cleaned) > MAX_NAME_LENGTH:
        raise ValueError(f"Name cannot be longer than {MAX_NAME_LENGTH} characters.")
    return cleaned


def _check_paging(limit: int, offset: int = 0) -> None:
    if limit < 1 or offset < 0:
        raise ValueError("limit must be positive and offset cannot be negative")


def _sqlstate(exc: BaseException) -> Optional[str]:
    return getattr(exc, "sqlstate", None)


def _like_prefix(prefix: str) -> str:
    """Escape LIKE wildcards so user text is matched literally, then add '%'."""
    return prefix.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


# Friend-id subquery: both directions as two index lookups (instead of an OR).
_FRIEND_IDS = (
    "SELECT user_id_2 AS id FROM public.friendships WHERE user_id_1 = %s "
    "UNION ALL "
    "SELECT user_id_1 AS id FROM public.friendships WHERE user_id_2 = %s"
)


def _missing_user_ids(cur, ids) -> list:
    cur.execute(
        "SELECT x FROM unnest(%s::int[]) AS x "
        "WHERE NOT EXISTS (SELECT 1 FROM public.users u WHERE u.id = x) ORDER BY x",
        (list(ids),),
    )
    return [row[0] for row in cur.fetchall()]


def _format_ids(ids, limit: int = 10) -> str:
    shown = ", ".join(str(i) for i in ids[:limit])
    return shown + (f" (+{len(ids) - limit} more)" if len(ids) > limit else "")


# ---------------------------------------------------------------------------
# Whole-network load (small datasets / CLI helpers)
# ---------------------------------------------------------------------------

@_cached_read
def load_network_from_database():
    """Return (users, friendships) as expected by the existing Graph builder."""
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name FROM public.users ORDER BY id")
            users = {user_id: name for user_id, name in cur.fetchall()}
            cur.execute(
                "SELECT user_id_1, user_id_2 FROM public.friendships "
                "ORDER BY user_id_1, user_id_2"
            )
            friendships = cur.fetchall()
    return users, friendships


# ---------------------------------------------------------------------------
# Users CRUD
# ---------------------------------------------------------------------------

@_cached_read
def get_user(user_id: int) -> Optional[dict]:
    """Return public profile fields, or None when the ID does not exist."""
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, email, bio, photo IS NOT NULL FROM public.users WHERE id = %s", (user_id,))
            row = cur.fetchone()
    return {"id": row[0], "name": row[1], "email": row[2], "bio": row[3], "has_photo": row[4]} if row else None


class EmailTakenError(ValueError):
    pass


def create_account(name: str, email: str, password_hash: str) -> dict:
    name = _clean_name(name)
    email = email.strip().lower()
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO public.users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id, name, email", (name, email, password_hash))
                row = cur.fetchone()
    except Exception as exc:
        if _sqlstate(exc) == "23505" and getattr(exc, "diag", None) and exc.diag.constraint_name == "users_email_lower_idx":
            raise EmailTakenError("That email already has an account") from exc
        raise
    return {"id": row[0], "name": row[1], "email": row[2], "bio": None, "has_photo": False}


def get_login_row(email: str) -> Optional[dict]:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, email, bio, photo IS NOT NULL, password_hash FROM public.users WHERE lower(email) = lower(%s)", (email.strip(),))
            row = cur.fetchone()
    return {"id": row[0], "name": row[1], "email": row[2], "bio": row[3], "has_photo": row[4], "password_hash": row[5]} if row else None


def update_profile(user_id: int, name: str, bio: Optional[str], email: Optional[str], bio_provided: bool = True) -> bool:
    name = _clean_name(name)
    if bio is not None:
        bio = bio.strip() or None
        if bio is not None and len(bio) > 300:
            raise ValueError("Bio cannot be longer than 300 characters.")
    if email is not None:
        email = email.strip().lower()
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE public.users SET name = %s, bio = CASE WHEN %s THEN %s ELSE bio END, email = COALESCE(%s, email) WHERE id = %s", (name, bio_provided, bio, email, user_id))
                return cur.rowcount > 0
    except Exception as exc:
        if _sqlstate(exc) == "23505" and getattr(exc, "diag", None) and exc.diag.constraint_name == "users_email_lower_idx":
            raise EmailTakenError("That email already has an account") from exc
        raise


def set_photo(user_id: int, data: bytes, photo_type: str) -> bool:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE public.users SET photo = %s, photo_type = %s WHERE id = %s", (data, photo_type, user_id))
            return cur.rowcount > 0


def clear_photo(user_id: int) -> bool:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE public.users SET photo = NULL, photo_type = NULL WHERE id = %s", (user_id,))
            return cur.rowcount > 0


@_cached_read
def get_photo(user_id: int):
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT photo, photo_type FROM public.users WHERE id = %s AND photo IS NOT NULL", (user_id,))
            return cur.fetchone()


def insert_user(user_id: int, name: str) -> dict:
    """Insert a user and return the inserted row. Duplicate IDs raise ValueError."""
    _check_id(user_id)
    name = _clean_name(name)
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO public.users (id, name) VALUES (%s, %s) RETURNING id, name",
                    (user_id, name),
                )
                row = cur.fetchone()
    except Exception as exc:
        if _sqlstate(exc) == "23505":
            raise ValueError(f"User ID {user_id} already exists.") from exc
        raise
    return {"id": row[0], "name": row[1]}


def update_user(user_id: int, name: str) -> bool:
    """Update a user's name. Return False if the user does not exist."""
    name = _clean_name(name)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE public.users SET name = %s WHERE id = %s",
                (name, user_id),
            )
            changed = cur.rowcount > 0
    return changed


def delete_user(user_id: int) -> bool:
    """Delete a user; ON DELETE CASCADE removes their friendship rows too."""
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM public.users WHERE id = %s", (user_id,))
            deleted = cur.rowcount > 0
    return deleted


# ---------------------------------------------------------------------------
# Friendships
# ---------------------------------------------------------------------------

def add_friendship(user_a: int, user_b: int) -> bool:
    """Add an undirected friendship once; return False if it already exists.

    Sorting IDs matches the database's user_id_1 < user_id_2 constraint.
    Self-links raise ValueError; unknown IDs raise ValueError naming them.
    """
    _check_id(user_a, "First user ID")
    _check_id(user_b, "Second user ID")
    if user_a == user_b:
        raise ValueError("A user cannot be friends with themselves.")
    first, second = sorted((user_a, user_b))
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO public.friendships (user_id_1, user_id_2) "
                    "VALUES (%s, %s) ON CONFLICT (user_id_1, user_id_2) DO NOTHING "
                    "RETURNING user_id_1",
                    (first, second),
                )
                inserted = cur.fetchone() is not None
    except Exception as exc:
        if _sqlstate(exc) == "23503":   # foreign-key violation: unknown user
            with _connect() as conn:
                with conn.cursor() as cur:
                    missing = _missing_user_ids(cur, (first, second))
            if missing:
                raise ValueError(f"User ID(s) not found: {_format_ids(missing)}.") from exc
        raise
    return inserted


def remove_friendship(user_a: int, user_b: int) -> bool:
    """Remove an undirected friendship; return False if it did not exist."""
    if user_a == user_b:
        return False
    first, second = sorted((user_a, user_b))
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM public.friendships "
                "WHERE user_id_1 = %s AND user_id_2 = %s",
                (first, second),
            )
            deleted = cur.rowcount > 0
    return deleted


def list_friendships(limit: int = 50, offset: int = 0) -> list[tuple[int, int]]:
    """Return one page of undirected friendship pairs in canonical ID order."""
    _check_paging(limit, offset)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id_1, user_id_2 FROM public.friendships "
                "ORDER BY user_id_1, user_id_2 LIMIT %s OFFSET %s",
                (limit, offset),
            )
            return cur.fetchall()


# ---------------------------------------------------------------------------
# Scalable query helpers used by the interactive menu.
# These functions keep browsing/analytics in PostgreSQL instead of loading
# the entire network into Python.
# ---------------------------------------------------------------------------

def connection_status() -> dict:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version(), current_database(), current_schema()")
            version, database, schema = cur.fetchone()
    return {"version": version, "database": database, "schema": schema}


@_cached_read
def count_users() -> int:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM public.users")
            return cur.fetchone()[0]


def count_friendships() -> int:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM public.friendships")
            return cur.fetchone()[0]


@_cached_read
def list_users(limit: int = 20, offset: int = 0) -> list[dict]:
    _check_paging(limit, offset)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name FROM public.users ORDER BY id LIMIT %s OFFSET %s",
                (limit, offset),
            )
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]


def count_users_by_prefix(prefix: str) -> int:
    # lower(name) LIKE lower(pattern) matches users_name_lower_prefix_idx (db/schema.sql).
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM public.users WHERE lower(name) LIKE lower(%s)",
                (_like_prefix(prefix),),
            )
            return cur.fetchone()[0]


def search_users_by_prefix(prefix: str, limit: int = 20, offset: int = 0) -> list[dict]:
    _check_paging(limit, offset)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name FROM public.users WHERE lower(name) LIKE lower(%s) "
                "ORDER BY lower(name), id LIMIT %s OFFSET %s",
                (_like_prefix(prefix), limit, offset),
            )
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]


@_cached_read
def list_friends(user_id: int, limit: int = 20, offset: int = 0) -> list[dict]:
    _check_paging(limit, offset)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""SELECT u.id, u.name
                    FROM ({_FRIEND_IDS}) AS fr
                    JOIN public.users u ON u.id = fr.id
                    ORDER BY u.id LIMIT %s OFFSET %s""",
                (user_id, user_id, limit, offset),
            )
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]


@_cached_read
def count_friends(user_id: int) -> int:
    # Two index-only counts; no double counting because user_id_1 < user_id_2.
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT COUNT(*) FROM public.friendships WHERE user_id_1 = %s) "
                "     + (SELECT COUNT(*) FROM public.friendships WHERE user_id_2 = %s)",
                (user_id, user_id),
            )
            return cur.fetchone()[0]


@_cached_read
def are_friends(user_a: int, user_b: int) -> bool:
    if user_a == user_b:
        return False
    first, second = sorted((user_a, user_b))
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS(SELECT 1 FROM public.friendships "
                "WHERE user_id_1 = %s AND user_id_2 = %s)",
                (first, second),
            )
            return cur.fetchone()[0]


def get_mutual_friends(user_a: int, user_b: int):
    """Return mutual friends as [{id, name}], or None if either user is missing."""
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS(SELECT 1 FROM public.users WHERE id = %s), "
                "EXISTS(SELECT 1 FROM public.users WHERE id = %s)",
                (user_a, user_b),
            )
            exists_a, exists_b = cur.fetchone()
            if not exists_a or not exists_b:
                return None
            cur.execute(
                f"""SELECT u.id, u.name
                    FROM ({_FRIEND_IDS}) AS a
                    JOIN ({_FRIEND_IDS}) AS b ON b.id = a.id
                    JOIN public.users u ON u.id = a.id
                    ORDER BY u.id""",
                (user_a, user_a, user_b, user_b),
            )
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]


@_cached_read
def list_dismissed(user_id: int) -> list[int]:
    """Return the dismissed user ids for this user, ordered by id."""
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT dismissed_id FROM public.dismissed WHERE user_id = %s ORDER BY dismissed_id",
                (user_id,),
            )
            return [row[0] for row in cur.fetchall()]

@_cached_read
def users_with_photo() -> set[int]:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM public.users WHERE photo IS NOT NULL")
            return {row[0] for row in cur.fetchall()}

@_cached_read
def pending_request_targets(user_id: int) -> set[int]:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT to_id FROM public.friend_requests WHERE from_id=%s AND status='pending'", (user_id,))
            return {row[0] for row in cur.fetchall()}

def dismiss_user(user_id: int, dismissed_id: int) -> bool:
    """Hide a person from suggestions; False if they were already hidden.

    A request this user sent them that is still pending is cancelled too, with
    the unread notification it created. Requests received from them are kept.
    """
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO public.dismissed(user_id,dismissed_id) VALUES(%s,%s) ON CONFLICT DO NOTHING RETURNING user_id", (user_id,dismissed_id))
                created = cur.fetchone() is not None
                cur.execute("DELETE FROM public.friend_requests WHERE from_id=%s AND to_id=%s AND status='pending'", (user_id,dismissed_id))
                if cur.rowcount > 0:
                    cur.execute("DELETE FROM public.notifications WHERE user_id=%s AND actor_id=%s AND \"read\"=FALSE AND message LIKE '%% sent you a friend request.'", (dismissed_id,user_id))
                return created
    except Exception as exc:
        if _sqlstate(exc) in {"23503", "23514"}: return False
        raise

def undo_dismiss(user_id: int, dismissed_id: int) -> bool:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM public.dismissed WHERE user_id=%s AND dismissed_id=%s", (user_id,dismissed_id))
            return cur.rowcount > 0

def create_friend_request(from_id: int, to_id: int) -> int:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO public.friend_requests(from_id,to_id) VALUES(%s,%s) RETURNING id", (from_id,to_id))
            rid=cur.fetchone()[0]
            cur.execute("SELECT name FROM public.users WHERE id=%s", (from_id,)); name=cur.fetchone()[0]
            cur.execute("INSERT INTO public.notifications(user_id,message,actor_id) VALUES(%s,%s,%s)", (to_id,f"{name} sent you a friend request.",from_id))
            return rid

@_cached_read
def list_friend_requests(user_id: int) -> tuple[list, list]:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT fr.id,fr.from_id,u.name,fr.created_at FROM public.friend_requests fr JOIN public.users u ON u.id=fr.from_id WHERE fr.to_id=%s AND fr.status='pending' ORDER BY fr.created_at,fr.id", (user_id,))
            received=cur.fetchall()
            cur.execute("SELECT id,to_id,status,created_at FROM public.friend_requests WHERE from_id=%s AND status='pending' ORDER BY created_at,id", (user_id,))
            sent=cur.fetchall()
    return received,sent

def answer_friend_request(request_id: int, status: str) -> dict | None:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT from_id,to_id,status FROM public.friend_requests WHERE id=%s FOR UPDATE", (request_id,)); row=cur.fetchone()
            if not row: return None
            if row[2] != 'pending': return {"status":row[2],"conflict":True}
            sender,receiver,_=row
            cur.execute("UPDATE public.friend_requests SET status=%s WHERE id=%s", (status,request_id))
            if status=='accepted':
                a,b=sorted((sender,receiver)); cur.execute("INSERT INTO public.friendships(user_id_1,user_id_2) VALUES(%s,%s) ON CONFLICT DO NOTHING", (a,b))
                cur.execute("SELECT name FROM public.users WHERE id=%s", (receiver,)); name=cur.fetchone()[0]
                cur.execute("INSERT INTO public.notifications(user_id,message,actor_id) VALUES(%s,%s,%s)", (sender,f"{name} accepted your friend request.",receiver))
            return {"status":status,"sender":sender,"receiver":receiver}

def insert_notifications(rows):
    if not rows: return
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO public.notifications(user_id,message,actor_id) VALUES(%s,%s,%s)", rows)

@_cached_read
def list_notifications(user_id):
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT n.id,n.message,n.read,n.created_at,n.actor_id,u.name,u.photo IS NOT NULL FROM public.notifications n LEFT JOIN public.users u ON u.id=n.actor_id WHERE n.user_id=%s ORDER BY n.created_at DESC,n.id DESC", (user_id,))
            return cur.fetchall()

def mark_notifications_read(user_id):
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute('UPDATE public.notifications SET "read"=TRUE WHERE user_id=%s AND "read"=FALSE', (user_id,))
            return cur.rowcount

def accept_pending_pair(user_a, user_b):
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE public.friend_requests SET status='accepted' WHERE status='pending' AND ((from_id=%s AND to_id=%s) OR (from_id=%s AND to_id=%s))", (user_a,user_b,user_b,user_a))
            return cur.rowcount


def average_friends() -> float:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT COALESCE(
                       (2.0 * (SELECT COUNT(*) FROM public.friendships)) /
                       NULLIF((SELECT COUNT(*) FROM public.users), 0), 0
                   )"""
            )
            return float(cur.fetchone()[0])


def most_connected_users(limit: int = 10) -> list[dict]:
    if limit < 1:
        raise ValueError("limit must be positive")
    # One pass over friendships computes every degree; far cheaper than
    # joining users to friendships with an OR condition.
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """WITH degree AS (
                       SELECT id, COUNT(*) AS friend_count
                       FROM (SELECT user_id_1 AS id FROM public.friendships
                             UNION ALL
                             SELECT user_id_2 AS id FROM public.friendships) AS ends
                       GROUP BY id
                   )
                   SELECT u.id, u.name, COALESCE(d.friend_count, 0) AS friend_count
                   FROM public.users u
                   LEFT JOIN degree d ON d.id = u.id
                   ORDER BY friend_count DESC, u.id
                   LIMIT %s""",
                (limit,),
            )
            return [{"id": r[0], "name": r[1], "friend_count": r[2]} for r in cur.fetchall()]


_NO_FRIENDS = (
    "NOT EXISTS (SELECT 1 FROM public.friendships f WHERE f.user_id_1 = u.id) "
    "AND NOT EXISTS (SELECT 1 FROM public.friendships f WHERE f.user_id_2 = u.id)"
)


def count_isolated_users() -> int:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM public.users u WHERE {_NO_FRIENDS}")
            return cur.fetchone()[0]


def users_without_friends(limit: int = 20, offset: int = 0) -> list[dict]:
    _check_paging(limit, offset)
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT u.id, u.name FROM public.users u WHERE {_NO_FRIENDS} "
                "ORDER BY u.id LIMIT %s OFFSET %s",
                (limit, offset),
            )
            return [{"id": r[0], "name": r[1]} for r in cur.fetchall()]


def load_two_hop_network(user_id: int):
    """Load only the selected user's direct friends and their incident edges.

    Returns (users: {id: name}, edges: [(id_1, id_2), ...]). Both reads run in
    one REPEATABLE READ snapshot so every edge endpoint has a user row, even if
    someone edits the network while this loads.
    """
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            cur.execute(
                f"""WITH direct AS ({_FRIEND_IDS})
                    SELECT f.user_id_1, f.user_id_2
                      FROM public.friendships f JOIN direct d ON f.user_id_1 = d.id
                    UNION
                    SELECT f.user_id_1, f.user_id_2
                      FROM public.friendships f JOIN direct d ON f.user_id_2 = d.id
                    ORDER BY 1, 2""",
                (user_id, user_id),
            )
            edges = cur.fetchall()
            ids = {user_id}
            for a, b in edges:
                ids.add(a)
                ids.add(b)
            cur.execute(
                "SELECT id, name FROM public.users WHERE id = ANY(%s) ORDER BY id",
                (sorted(ids),),
            )
            users = {r[0]: r[1] for r in cur.fetchall()}
    return users, edges


# ---------------------------------------------------------------------------
# CSV import / export
# ---------------------------------------------------------------------------

def import_users_csv(path: str) -> int:
    """Insert users from an id,name CSV; existing IDs are skipped. Returns rows inserted.

    The file is validated completely first (errors name the CSV line) and the
    insert is a single transaction, so a bad file changes nothing.
    """
    import csv
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not {"id", "name"}.issubset(reader.fieldnames):
            raise ValueError("Users CSV must have id,name columns.")
        for row in reader:
            line = reader.line_num
            try:
                uid = _check_id(int((row["id"] or "").strip()))
                name = _clean_name(row["name"] or "")
            except ValueError as exc:
                raise ValueError(f"Users CSV line {line}: {exc}") from None
            rows.append((uid, name))
    first_seen = {}
    for uid, name in rows:                     # duplicate IDs in the file: first one wins
        first_seen.setdefault(uid, (uid, name))
    rows = list(first_seen.values())
    if not rows:
        return 0
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO public.users (id, name) VALUES (%s, %s) "
                "ON CONFLICT (id) DO NOTHING", rows
            )
            inserted = cur.rowcount
    return inserted


def import_friendships_csv(path: str) -> int:
    """Insert friendships from an id_a,id_b CSV; duplicates/self-links are skipped.

    Every referenced user must already exist; otherwise nothing is inserted and
    a ValueError lists the missing IDs. Returns rows inserted.
    """
    import csv
    pairs = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not {"id_a", "id_b"}.issubset(reader.fieldnames):
            raise ValueError("Friendships CSV must have id_a,id_b columns.")
        for row in reader:
            line = reader.line_num
            try:
                a = _check_id(int((row["id_a"] or "").strip()))
                b = _check_id(int((row["id_b"] or "").strip()))
            except ValueError as exc:
                raise ValueError(f"Friendships CSV line {line}: {exc}") from None
            if a == b:
                continue
            pairs.append(tuple(sorted((a, b))))
    pairs = list(dict.fromkeys(pairs))
    if not pairs:
        return 0
    with _connect() as conn:
        with conn.cursor() as cur:
            referenced = sorted({i for pair in pairs for i in pair})
            missing = _missing_user_ids(cur, referenced)
            if missing:
                raise ValueError(
                    f"Friendships CSV refers to user IDs that do not exist: "
                    f"{_format_ids(missing)}. Import those users first."
                )
            cur.executemany(
                "INSERT INTO public.friendships (user_id_1, user_id_2) "
                "VALUES (%s, %s) ON CONFLICT DO NOTHING", pairs
            )
            inserted = cur.rowcount
    return inserted


def export_csv(path: str, friendships: bool = False) -> int:
    """Write users (id,name) or friendships (id_a,id_b) to CSV; returns rows written.

    Rows are streamed with a server-side cursor (constant memory) into a
    temporary file that replaces ``path`` only when the export succeeds.
    """
    import csv
    query = (
        "SELECT user_id_1, user_id_2 FROM public.friendships ORDER BY user_id_1, user_id_2"
        if friendships else "SELECT id, name FROM public.users ORDER BY id"
    )
    headers = ["id_a", "id_b"] if friendships else ["id", "name"]
    tmp_path = f"{path}.tmp"
    count = 0
    try:
        with open(tmp_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers)
            with _connect() as conn:
                with conn.cursor(name="export_csv_cursor") as cur:
                    cur.itersize = 5000
                    cur.execute(query)
                    for row in cur:
                        writer.writerow(row)
                        count += 1
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise
    return count
