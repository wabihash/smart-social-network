"""CSV loading and data cleaning.

Owner: Rebira

A "report" is a dict with this shape (keep it identical so main.py can print it):
    {
        "loaded":  int,                    # rows accepted
        "skipped": list[tuple[int, str]],  # (line_number, reason) for rejected rows
    }

Line numbers are the real line numbers in the file, so the header is line 1
and the first data row is line 2. Completely empty lines (for example a
trailing newline) are not data, so they are ignored and not reported.

Time:  O(n) for each loader, where n is the number of rows. Every check
       (id lookup, duplicate check) is a set/dict lookup, which is O(1) on
       average.
Space: O(n) for the result plus the "seen" set / dict.
"""

import csv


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


def _parse_id(text):
    """Return text as an int, or None if it is not a whole number."""
    try:
        return int(text.strip())
    except ValueError:
        return None


def load_users(path):
    """Load users from a CSV file with header `id,name`.

    Cleaning rules:
        - skip rows with a blank / whitespace-only name
        - skip rows whose id is not an integer
        - skip duplicate ids (keep the first one)
        - strip surrounding whitespace from names

    Returns:
        (users, report) where users is dict[int, str] (id -> name).

    Time: O(n) for n rows.
    """
    users = {}
    skipped = []

    for line_no, row in _read_rows(path):
        if len(row) != 2:
            skipped.append((line_no, f"expected 2 columns (id,name), got {len(row)}"))
            continue

        user_id = _parse_id(row[0])
        name = row[1].strip()

        if user_id is None:
            skipped.append((line_no, f"invalid id {row[0].strip()!r}"))
        elif not name:
            skipped.append((line_no, f"blank name for id {user_id}"))
        elif user_id in users:
            skipped.append((line_no, f"duplicate user id {user_id}"))
        else:
            users[user_id] = name

    return users, {"loaded": len(users), "skipped": skipped}


def load_friendships(path, users):
    """Load friendships from a CSV file with header `id_a,id_b`.

    Args:
        path:  path to the CSV file.
        users: dict[int, str] of valid users (output of load_users).

    Cleaning rules:
        - skip self-links (id_a == id_b)
        - skip rows referencing an id not in `users`
        - skip duplicates, including reversed pairs (2,1 duplicates 1,2)
        - skip rows whose ids are not integers

    Returns:
        (friendships, report) where friendships is list[tuple[int, int]].

    Time: O(n) for n rows.
    """
    friendships = []
    seen = set()        # each pair stored smaller-id-first, so (2,1) == (1,2)
    skipped = []

    for line_no, row in _read_rows(path):
        if len(row) != 2:
            skipped.append((line_no, f"expected 2 columns (id_a,id_b), got {len(row)}"))
            continue

        a = _parse_id(row[0])
        b = _parse_id(row[1])

        if a is None or b is None:
            skipped.append((line_no, f"invalid id in {row[0].strip()},{row[1].strip()}"))
        elif a == b:
            skipped.append((line_no, f"self-link {a},{b}"))
        elif a not in users or b not in users:
            unknown = a if a not in users else b
            skipped.append((line_no, f"unknown user id {unknown}"))
        else:
            key = (a, b) if a < b else (b, a)
            if key in seen:
                skipped.append((line_no, f"duplicate friendship {a},{b}"))
            else:
                seen.add(key)
                friendships.append((a, b))

    return friendships, {"loaded": len(friendships), "skipped": skipped}
