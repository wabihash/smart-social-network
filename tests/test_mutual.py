"""Tests for src/mutual.py """


import unittest

from src.graph import Graph
from src.mutual import count_mutuals


def make_abel_graph():
    g = Graph()

    users = [
        (1, "Abel Tadesse"),
        (2, "Ruth Kebede"),
        (3, "Liya Daniel"),
        (4, "Selam Bekele"),
        (5, "Dawit Alemu")
    ]

    for uid, name in users:
        g.add_user(uid, name)

    friendships = [
        (1, 2),
        (1, 3),
        (2, 4),
        (3, 4),
        (2, 5)
    ]

    for a, b in friendships:
        g.add_friendship(a, b)

    return g


class TestMutual(unittest.TestCase):

    # Test 1: Abel example
    def test_abel_example(self):
        g = make_abel_graph()

        result = count_mutuals(g, 1, [4, 5])

        expected = {
            4: [2, 3],
            5: [2]
        }

        self.assertEqual(result, expected)

    # Test 2: No candidates
    def test_no_candidates(self):
        g = make_abel_graph()

        result = count_mutuals(g, 1, [])

        self.assertEqual(result, {})

    # Test 3: Candidate with zero mutual friends
    def test_zero_mutual_friends(self):
        g = Graph()

        g.add_user(1, "Abel")
        g.add_user(2, "Ruth")
        g.add_user(3, "Selam")

        g.add_friendship(1, 2)

        result = count_mutuals(g, 1, [3])

        expected = {
            3: []
        }

        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
