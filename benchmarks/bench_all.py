"""Phase 3 timing measurements for the Smart Social Network."""

import csv
import time
from pathlib import Path

from src.bfs import bfs_depth2
from src.graph import Graph
from src.merge_sort import merge_sort
from src.mutual import count_mutuals
from src.trie import Trie

BENCHMARK_SIZES = (100, 1000, 5000)
RESULTS_PATH = Path(__file__).with_name("results.csv")
CSV_COLUMNS = ("operation", "n", "median_ms")


def _milliseconds(start):
    return (time.perf_counter() - start) * 1000.0


def make_network(size):
    graph = Graph()
    for user_id in range(1, size + 1):
        graph.add_user(user_id, f"User {user_id}")
    for user_id in range(1, size):
        graph.add_friendship(user_id, user_id + 1)
        if user_id + 10 <= size:
            graph.add_friendship(user_id, user_id + 10)
    return graph


def benchmark_graph_build(size):
    start = time.perf_counter()
    make_network(size)
    return _milliseconds(start)


def benchmark_bfs(graph, size):
    start = time.perf_counter()
    bfs_depth2(graph, 1)
    return _milliseconds(start)


def benchmark_mutuals(graph, size):
    friends, candidates = bfs_depth2(graph, 1)
    start = time.perf_counter()
    count_mutuals(graph, 1, candidates)
    return _milliseconds(start)


def benchmark_merge_sort(size):
    items = [
        (user_id, f"User {user_id}", (size - user_id) % 20)
        for user_id in range(1, size + 1)
    ]
    start = time.perf_counter()
    merge_sort(items, key=lambda item: item[2])
    return _milliseconds(start)


def benchmark_trie(size):
    trie = Trie()
    start = time.perf_counter()
    for user_id in range(1, size + 1):
        trie.insert(f"User {user_id}", user_id)
    trie.starts_with("User")
    return _milliseconds(start)


def bench_size(size):
    graph = make_network(size)
    return {
        "Graph build": benchmark_graph_build(size),
        "BFS depth-2": benchmark_bfs(graph, size),
        "Mutual counts": benchmark_mutuals(graph, size),
        "Merge sort": benchmark_merge_sort(size),
        "Trie build/search": benchmark_trie(size),
    }


def main():
    print(
        f"{'Operation':<20} {'Size':>8} "
        f"{'Time (ms)':>12}"
    )
    print("-" * 42)

    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=CSV_COLUMNS,
            lineterminator="\n",
        )
        writer.writeheader()
        for size in BENCHMARK_SIZES:
            for operation, elapsed_ms in bench_size(size).items():
                print(f"{operation:<20} {size:>8} {elapsed_ms:>12.3f}")
                writer.writerow({
                    "operation": operation,
                    "n": size,
                    "median_ms": elapsed_ms,
                })


if __name__ == "__main__":
    main()
