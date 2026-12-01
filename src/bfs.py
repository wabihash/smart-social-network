"""Breadth-first search limited to depth 2 (friends and friends-of-friends).

Owner: Milki
"""

from src.queue import Queue  # noqa: F401  (must be used by bfs_depth2)


def bfs_depth2(graph, user):
    """Run BFS from `user` up to depth 2 using the custom Queue.

    Args:
        graph: a Graph instance.
        user:  starting user id.

    Returns:
        (friends_set, candidates_set)
            friends_set:    set of ids at depth 1 (direct friends).
            candidates_set: set of ids at depth 2 (friends of friends). It
                            excludes `user` itself and anyone in friends_set.

    Time: O(V + E) in the worst case.
    """
    raise NotImplementedError
