"""Undirected friendship graph stored as an adjacency list (dict of sets).

Owner: Kidus
"""


class Graph:
    """Undirected graph of users.

    Internal structure (suggested):
        self._adj   : dict[int, set[int]]  user id -> set of friend ids
        self._names : dict[int, str]       user id -> display name
    """

    def __init__(self):
        """Create an empty graph."""
        raise NotImplementedError

    def add_user(self, user_id, name):
        """Add a user (vertex) with the given id and name.

        Adding an existing id must not erase that user's friendships.
        Time: O(1) average.
        """
        raise NotImplementedError

    def add_friendship(self, a, b):
        """Add an undirected edge between users a and b.

        Both users must already exist. Self-links (a == b) must be ignored or
        rejected. Adding an existing edge must not create a duplicate.
        Time: O(1) average.
        """
        raise NotImplementedError

    def friends_of(self, user_id):
        """Return the set of friend ids of user_id.

        Returns: set[int] (a copy, so callers cannot mutate the graph).
        Time: O(d) where d = degree of the user (for the copy).
        """
        raise NotImplementedError

    def are_friends(self, a, b):
        """Return True if a and b are directly connected, else False.

        Time: O(1) average.
        """
        raise NotImplementedError

    def name_of(self, user_id):
        """Return the display name of user_id.

        Time: O(1) average.
        """
        raise NotImplementedError
