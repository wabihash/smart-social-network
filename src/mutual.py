"""Mutual-friend counting.

Owner: Mariamawit
"""


def count_mutuals(graph, user, candidates):
    """For each candidate, list the friends they share with `user`.

    Args:
        graph:      a Graph instance.
        user:       the user we are recommending for.
        candidates: iterable of candidate ids (from bfs_depth2).

    Returns:
        dict[int, list[int]] mapping candidate id -> list of shared friend ids,
        sorted ascending so the output is deterministic.

    Time: O(C * d) where C = number of candidates, d = max degree.
    """
    raise NotImplementedError
