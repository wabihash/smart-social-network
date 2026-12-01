"""Merge sort for ranking recommendations.

Owner: Melat

Built-in sorted() / list.sort() are NOT allowed.
Items are tuples of the form (user_id, name, mutual_count).
"""


def merge_sort(items, key):
    """Return a NEW list of items sorted by key(item) in DESCENDING order.

    Ties (equal key) are broken by name (item[1]) in ASCENDING alphabetical
    order. The input list must not be modified.

    Args:
        items: list of (user_id, name, mutual_count) tuples.
        key:   callable item -> number, e.g. lambda t: t[2].

    Time: O(n log n). Space: O(n).
    """
    raise NotImplementedError


def top_n(items, n):
    """Return the first n items of an already-sorted list.

    If n is larger than len(items), return all items. If n <= 0, return [].
    Time: O(n).
    """
    raise NotImplementedError
