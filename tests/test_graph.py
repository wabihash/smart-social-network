"""Tests for src/graph.py (owner: Kidus)."""

import unittest

from src.graph import Graph


class TestGraph(unittest.TestCase):
    def test_friendship_is_undirected(self):
        g = Graph()
        g.add_user(1, "Abel Tadesse")
        g.add_user(2, "Ruth Kebede")
        g.add_friendship(1, 2)
        self.assertTrue(g.are_friends(1, 2))
        self.assertTrue(g.are_friends(2, 1))
        self.assertEqual(g.friends_of(1), {2})

    # TODO edge cases:
    # - user with no friends -> friends_of returns empty set
    # - adding the same friendship twice (and reversed) does not duplicate
    # - self-link add_friendship(1, 1) is ignored / rejected
    # - add_friendship with an unknown user id
    # - re-adding an existing user does not wipe their friendships
    # - friends_of returns a copy (mutating it does not change the graph)
    # - name_of for an unknown id
    # - are_friends for two users who are not connected
