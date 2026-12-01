"""CSV loading and data cleaning.

Owner: Rebira

A "report" is a dict with this shape (keep it identical so main.py can print it):
    {
        "loaded":  int,                    # rows accepted
        "skipped": list[tuple[int, str]],  # (line_number, reason) for rejected rows
    }
"""


def load_users(path):
    """Load users from a CSV file with header `id,name`.

    Cleaning rules:
        - skip rows with a blank / whitespace-only name
        - skip rows whose id is not an integer
        - skip duplicate ids (keep the first one)
        - strip surrounding whitespace from names

    Returns:
        (users, report) where users is dict[int, str] (id -> name).
    """
    raise NotImplementedError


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
    """
    raise NotImplementedError
