"""Tests for src/bfs.py (owner: Milki)."""

import ast
import inspect
import unittest
from unittest import mock

import src.bfs as bfs_module
from src.bfs import bfs_depth2
from src.graph import Graph
from src.queue import Queue


def imported_modules(module):
    """Return every module name imported by `module` (parsed, not text-searched)."""
    tree = ast.parse(inspect.getsource(module))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module or "")
    return names


def sample_graph():
    g = Graph()
    for uid, name in [(1, "Abel Tadesse"), (2, "Ruth Kebede"), (3, "Liya Daniel"),
                      (4, "Selam Bekele"), (5, "Dawit Alemu")]:
        g.add_user(uid, name)
    for a, b in [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]:
        g.add_friendship(a, b)
    return g


def make_graph(n_users, edges):
    """Build a Graph with users 1..n_users and the given edges."""
    g = Graph()
    for uid in range(1, n_users + 1):
        g.add_user(uid, f"User {uid}")
    for a, b in edges:
        g.add_friendship(a, b)
    return g


class TestBFS(unittest.TestCase):
    def test_depth2_sample(self):
        friends, candidates = bfs_depth2(sample_graph(), 1)
        self.assertEqual(friends, {2, 3})
        self.assertEqual(candidates, {4, 5})

    def test_returns_tuple_of_two_sets(self):
        result = bfs_depth2(sample_graph(), 1)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], set)
        self.assertIsInstance(result[1], set)

    def test_user_with_no_friends(self):
        g = make_graph(3, [(2, 3)])
        self.assertEqual(bfs_depth2(g, 1), (set(), set()))

    def test_empty_graph_unknown_user(self):
        self.assertEqual(bfs_depth2(Graph(), 99), (set(), set()))

    def test_start_user_never_in_candidates(self):
        # Every friend of 1 links back to 1, and 2-3 form a triangle with 1.
        g = make_graph(4, [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4)])
        friends, candidates = bfs_depth2(g, 1)
        self.assertNotIn(1, candidates)
        self.assertNotIn(1, friends)

    def test_direct_friends_never_in_candidates_triangle(self):
        # Triangle 1-2-3: 3 is a friend of 2, but also a direct friend of 1.
        g = make_graph(3, [(1, 2), (2, 3), (1, 3)])
        friends, candidates = bfs_depth2(g, 1)
        self.assertEqual(friends, {2, 3})
        self.assertEqual(candidates, set())

    def test_friends_and_candidates_are_disjoint(self):
        friends, candidates = bfs_depth2(sample_graph(), 1)
        self.assertEqual(friends & candidates, set())

    def test_depth3_users_not_included(self):
        # Chain 1-2-3-4-5: 4 and 5 are 3+ hops away.
        g = make_graph(5, [(1, 2), (2, 3), (3, 4), (4, 5)])
        friends, candidates = bfs_depth2(g, 1)
        self.assertEqual(friends, {2})
        self.assertEqual(candidates, {3})

    def test_cycle_terminates_and_is_correct(self):
        # Cycle 1-2-3-4-5-6-1: from 1, friends {2, 6}, candidates {3, 5}; 4 is depth 3.
        g = make_graph(6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)])
        friends, candidates = bfs_depth2(g, 1)
        self.assertEqual(friends, {2, 6})
        self.assertEqual(candidates, {3, 5})

    def test_candidate_reached_by_two_paths_counted_once(self):
        # 4 is reachable via 2 and via 3 (the "Selam" case).
        friends, candidates = bfs_depth2(sample_graph(), 1)
        self.assertEqual(candidates, {4, 5})

    def test_disconnected_component_not_reached(self):
        g = make_graph(6, [(1, 2), (2, 3), (4, 5), (5, 6)])
        friends, candidates = bfs_depth2(g, 1)
        self.assertEqual(friends, {2})
        self.assertEqual(candidates, {3})
        for uid in (4, 5, 6):
            self.assertNotIn(uid, friends | candidates)

    def test_from_middle_of_graph(self):
        # Start from Selam (4) in the sample graph.
        friends, candidates = bfs_depth2(sample_graph(), 4)
        self.assertEqual(friends, {2, 3})
        self.assertEqual(candidates, {1, 5})

    def test_does_not_modify_graph(self):
        g = sample_graph()
        before = {uid: g.friends_of(uid) for uid in g.users()}
        bfs_depth2(g, 1)
        after = {uid: g.friends_of(uid) for uid in g.users()}
        self.assertEqual(before, after)

    def test_uses_custom_queue(self):
        created = []

        class SpyQueue(Queue):
            def __init__(self):
                super().__init__()
                created.append(self)

        with mock.patch.object(bfs_module, "Queue", SpyQueue):
            friends, candidates = bfs_depth2(sample_graph(), 1)
        self.assertEqual(len(created), 1)
        self.assertEqual(friends, {2, 3})
        self.assertEqual(candidates, {4, 5})

    def test_does_not_use_collections_deque(self):
        self.assertNotIn("collections", imported_modules(bfs_module))


if __name__ == "__main__":
    unittest.main()
