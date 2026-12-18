"""Tests for the Phase 3 benchmark helpers."""

import ast
import subprocess
import sys
import unittest
from pathlib import Path

from benchmarks import bench_all


OPERATIONS = (
    "build graph",
    "build trie",
    "bfs depth 2",
    "count mutuals",
    "merge sort candidates",
    "trie prefix 'User'",
    "recommend (full)",
)


class TestBenchAll(unittest.TestCase):
    def test_make_network_returns_n_users_and_valid_friendships(self):
        size = 50
        users, friendships = bench_all.make_network(size)

        self.assertEqual(len(users), size)
        for user_a, user_b in friendships:
            self.assertNotEqual(user_a, user_b)
            self.assertGreaterEqual(user_a, 1)
            self.assertLessEqual(user_a, size)
            self.assertGreaterEqual(user_b, 1)
            self.assertLessEqual(user_b, size)

    def test_make_network_is_reproducible_with_fixed_seed(self):
        self.assertEqual(
            bench_all.make_network(50),
            bench_all.make_network(50),
        )

    def test_bench_size_returns_nonnegative_time_for_each_operation(self):
        results = bench_all.bench_size(50)

        self.assertEqual(tuple(results), OPERATIONS)
        for elapsed_ms in results.values():
            self.assertIsInstance(elapsed_ms, (int, float))
            self.assertGreaterEqual(elapsed_ms, 0)

    def test_import_does_not_run_benchmark_and_main_is_guarded(self):
        result = subprocess.run(
            [sys.executable, "-c", "import benchmarks.bench_all"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

        module_path = Path(bench_all.__file__)
        tree = ast.parse(module_path.read_text(encoding="utf-8"))
        main_calls = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "main"
        ]
        main_guards = [
            node
            for node in tree.body
            if isinstance(node, ast.If)
            and isinstance(node.test, ast.Compare)
            and isinstance(node.test.left, ast.Name)
            and node.test.left.id == "__name__"
            and len(node.test.ops) == 1
            and isinstance(node.test.ops[0], ast.Eq)
            and len(node.test.comparators) == 1
            and isinstance(node.test.comparators[0], ast.Constant)
            and node.test.comparators[0].value == "__main__"
        ]

        self.assertEqual(len(main_calls), 1)
        self.assertEqual(len(main_guards), 1)
        self.assertIn(main_calls[0], ast.walk(main_guards[0]))


if __name__ == "__main__":
    unittest.main()
