"""Breadth-first search limited to depth 2 (friends and friends-of-friends).

Owner: Milki

How it works: start at `user` (depth 0) and visit users level by level using
the custom Queue. Each queue entry is (user_id, depth). Users at depth 1 are
direct friends; users at depth 2 are friend-of-friend candidates. We never
expand a user at depth 2, so depth 3 and beyond are never reached. The
`visited` set guarantees each user is enqueued once, so cycles are safe and
the start user / direct friends can never end up in the candidates.

Time:  O(V + E) in the worst case (each reached user enqueued once, each of
       their edges looked at once). In practice it only touches users
       within 2 hops, so it is O(d^2) for max degree d.
Space: O(V) for the visited set and the queue.
"""

from src.queue import Queue

MAX_DEPTH = 2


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
    friends = set()
    candidates = set()

    visited = {user}
    queue = Queue()
    queue.enqueue((user, 0))

    while not queue.is_empty():
        current, depth = queue.dequeue()

        if depth == 1:
            friends.add(current)
        elif depth == 2:
            candidates.add(current)

        if depth == MAX_DEPTH:      # stop here: don't look past depth 2
            continue

        for friend in graph.friends_of(current):
            if friend not in visited:
                visited.add(friend)
                queue.enqueue((friend, depth + 1))

    return friends, candidates
