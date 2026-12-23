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

    def test_more_friendships_per_user_adds_friends_not_users(self):
        few_users, few = bench_all.make_network(50)
        many_users, many = bench_all.make_network(50, per_user=20)

        self.assertEqual(few_users, many_users)
        self.assertGreater(len(many), 3 * len(few))

    def test_run_friends_times_each_step_for_each_number_of_friends(self):
        data = bench_all.run_friends(friends=[4, 10], users=50)

        self.assertEqual(data["users"], 50)
        self.assertEqual(data["friends"], [4, 10])
        self.assertEqual([op["name"] for op in data["operations"]], bench_all.FRIENDS_TEST_STEPS)
        for op in data["operations"]:
            self.assertEqual(len(op["times_ms"]), 2)
            self.assertTrue(op["big_o"].startswith("O("), op["name"])

    def test_theory_steps_use_the_real_numbers_of_the_network(self):
        # User 1 has friends 2 and 3. Candidates: 4 (shares 2 and 3), 5 (shares 3).
        users = {i: "User 0" + str(i) for i in range(1, 6)}
        friendships = [(1, 2), (1, 3), (2, 4), (3, 4), (3, 5)]
        graph = bench_all.build_graph(users, friendships)
        trie = bench_all.build_trie(users)
        mutuals = bench_all.count_mutuals(graph, 1, [4, 5])

        steps = bench_all.theory_steps(users, friendships, graph, trie, mutuals)

        self.assertEqual(tuple(steps), OPERATIONS)
        self.assertEqual(steps["build graph"], 5 + 5)
        self.assertEqual(steps["build trie"], 5 * len("User 01"))
        self.assertEqual(steps["bfs depth 2"], 2 + (2 + 3))
        self.assertEqual(steps["count mutuals"], 2 * 2 + (2 ** 2 + 1 ** 2))
        self.assertEqual(steps["merge sort candidates"], 2)
        # Nodes from the prefix down: "r", " ", "0", then one per last digit.
        self.assertEqual(steps["trie prefix 'User'"], 4 + 8 + 5)
        self.assertEqual(steps["recommend (full)"], 7 + 9 + 2)

    def test_run_gives_theory_steps_for_every_time(self):
        data = bench_all.run([20, 50])

        self.assertEqual(len(data["timed_user"]), 2)
        for op in data["operations"]:
            self.assertEqual(len(op["steps"]), len(op["times_ms"]))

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
