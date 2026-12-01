"""Tests for src/bfs.py (owner: Milki)."""

import unittest

from src.bfs import bfs_depth2
from src.graph import Graph


def sample_graph():
    g = Graph()
    for uid, name in [(1, "Abel Tadesse"), (2, "Ruth Kebede"), (3, "Liya Daniel"),
                      (4, "Selam Bekele"), (5, "Dawit Alemu")]:
        g.add_user(uid, name)
    for a, b in [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]:
        g.add_friendship(a, b)
    return g


class TestBFS(unittest.TestCase):
    def test_depth2_sample(self):
        friends, candidates = bfs_depth2(sample_graph(), 1)
        self.assertEqual(friends, {2, 3})
        self.assertEqual(candidates, {4, 5})

    # TODO edge cases:
    # - user with no friends -> (set(), set())
    # - start user never appears in candidates
    # - direct friends never appear in candidates (triangle 1-2-3)
    # - depth-3 users are NOT included (chain 1-2-3-4)
    # - disconnected components are not reached
    # - verify the custom Queue is used (no collections.deque)
