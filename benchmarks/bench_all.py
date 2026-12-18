"""Phase 3 timing measurements for the Smart Social Network."""

import time

from src.bfs import bfs_depth2
from src.graph import Graph
from src.merge_sort import merge_sort
from src.mutual import count_mutuals
from src.trie import Trie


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


def main():
    sizes = (100, 1000, 5000)
    print(
        f"{'Operation':<20} {'Size':>8} "
        f"{'Time (ms)':>12}"
    )
    print("-" * 42)

    for size in sizes:
        graph = make_network(size)
        print(
            f"{'Graph build':<20} {size:>8} "
            f"{benchmark_graph_build(size):>12.3f}"
        )
        print(
            f"{'BFS depth-2':<20} {size:>8} "
            f"{benchmark_bfs(graph, size):>12.3f}"
        )
        print(
            f"{'Mutual counts':<20} {size:>8} "
            f"{benchmark_mutuals(graph, size):>12.3f}"
        )
        print(
            f"{'Merge sort':<20} {size:>8} "
            f"{benchmark_merge_sort(size):>12.3f}"
        )
        print(
            f"{'Trie build/search':<20} {size:>8} "
            f"{benchmark_trie(size):>12.3f}"
        )


if __name__ == "__main__":
    main()
