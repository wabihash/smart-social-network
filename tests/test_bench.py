"""Tests for the Phase 3 benchmark script."""

import csv
import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from benchmarks import bench_all


OPERATIONS = (
    "Graph build",
    "BFS depth-2",
    "Mutual counts",
    "Merge sort",
    "Trie build/search",
)


def network_snapshot(graph):
    return (
        tuple(graph.users()),
        tuple(
            (user_id, friend_id)
            for user_id in graph.users()
            for friend_id in sorted(graph.friends_of(user_id))
        ),
    )


class TestBench(unittest.TestCase):
    def test_make_network_has_users_and_valid_friendships(self):
        size = 50
        graph = bench_all.make_network(size)
        user_ids = set(graph.users())

        self.assertEqual(len(user_ids), size)
        self.assertEqual(user_ids, set(range(1, size + 1)))
        for user_id in user_ids:
            for friend_id in graph.friends_of(user_id):
                self.assertNotEqual(user_id, friend_id)
                self.assertGreaterEqual(friend_id, 1)
                self.assertLessEqual(friend_id, size)

    def test_make_network_is_reproducible_with_fixed_seed(self):
        random.seed(42)
        first = network_snapshot(bench_all.make_network(50))
        random.seed(42)
        second = network_snapshot(bench_all.make_network(50))

        self.assertEqual(first, second)

    def test_bench_size_returns_nonnegative_time_for_each_operation(self):
        results = bench_all.bench_size(50)

        self.assertEqual(set(results), set(OPERATIONS))
        for elapsed_ms in results.values():
            self.assertIsInstance(elapsed_ms, (int, float))
            self.assertGreaterEqual(elapsed_ms, 0)

    def test_main_writes_csv_header_and_one_row_per_operation_and_size(self):
        with tempfile.TemporaryDirectory() as directory:
            results_path = Path(directory) / "results.csv"
            output = io.StringIO()
            with patch.object(bench_all, "RESULTS_PATH", results_path), \
                    patch.object(bench_all, "BENCHMARK_SIZES", (50,)), \
                    redirect_stdout(output):
                bench_all.main()

            with results_path.open(newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                rows = list(reader)

        self.assertEqual(reader.fieldnames, ["operation", "n", "median_ms"])
        self.assertEqual(len(rows), len(OPERATIONS))
        self.assertEqual({row["operation"] for row in rows}, set(OPERATIONS))
        self.assertTrue(all(row["n"] == "50" for row in rows))
        self.assertTrue(all(float(row["median_ms"]) >= 0 for row in rows))
        self.assertIn("Operation", output.getvalue())


if __name__ == "__main__":
    unittest.main()
