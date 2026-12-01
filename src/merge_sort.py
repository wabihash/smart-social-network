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
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    return merge(left, right, key)


def merge(left, right, key):
    """Merge two sorted lists into one sorted list."""
    merged = []
    i, j = 0, 0

    while i < len(left) and j < len(right):
        if key(left[i]) > key(right[j]):
            merged.append(left[i])
            i += 1
        elif key(left[i]) < key(right[j]):
            merged.append(right[j])
            j += 1
        else:
            # Ties are broken by name in ascending alphabetical order
            if left[i][1] <= right[j][1]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1

    # Append any remaining items from either list
    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged


def top_n(items, n):
    """Return the first n items of an already-sorted list.

    If n is larger than len(items), return all items. If n <= 0, return [].
    Time: O(n).
    """
    if n <= 0:
        return []
    return items[:n]
