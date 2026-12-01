"""Tests for src/mutual.py (owner: Mariamawit)."""

import unittest

from src.graph import Graph
from src.mutual import count_mutuals


def sample_graph():
    g = Graph()
    for uid, name in [(1, "Abel Tadesse"), (2, "Ruth Kebede"), (3, "Liya Daniel"),
                      (4, "Selam Bekele"), (5, "Dawit Alemu")]:
        g.add_user(uid, name)
    for a, b in [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]:
        g.add_friendship(a, b)
    return g


class TestMutual(unittest.TestCase):
    def test_sample_mutuals(self):
        result = count_mutuals(sample_graph(), 1, {4, 5})
        self.assertEqual(result, {4: [2, 3], 5: [2]})

    # TODO edge cases:
    # - empty candidates -> {}
    # - candidate with zero mutual friends -> [] (or excluded? agree with team)
    # - shared friend lists are sorted ascending
    # - candidates given as list vs set give the same result
    # - user with no friends
