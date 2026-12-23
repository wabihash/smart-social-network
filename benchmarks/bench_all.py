"""Phase 3 timing: measure the main operations at several input sizes.

Run from the project root, on the presenting laptop:
    python -m benchmarks.bench_all

Each size builds a random network with a fixed seed, then times each step.
Each step runs three times and the median is reported, in milliseconds.
"""

import random
import statistics
import time

from src.bfs import bfs_depth2
from src.graph import Graph
from src.main import build_graph, build_trie, recommend
from src.merge_sort import merge_sort
from src.mutual import count_mutuals

SIZES = [100, 1000, 5000, 10000]
FRIENDSHIPS_PER_USER = 5
SEED = 42
RUNS = 3


def make_network(n, seed=SEED):
    """Return (users, friendships) for n users.

    It adds n * FRIENDSHIPS_PER_USER random friendships. Each one counts for
    both people, so the average user ends up with about 10 friends.
    """
    rng = random.Random(seed)
    users = {i: f"User {i:05d}" for i in range(1, n + 1)}
    friendships = []
    for _ in range(n * FRIENDSHIPS_PER_USER):
        a, b = rng.randint(1, n), rng.randint(1, n)
        if a != b:
            friendships.append((a, b))
    return users, friendships


def median_ms(func):
    """Run func RUNS times and return the median time in milliseconds."""
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        func()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def bench_size(n):
    users, friendships = make_network(n)
    graph = build_graph(users, friendships)
    trie = build_trie(users)
    _friends, candidates = bfs_depth2(graph, 1)
    mutuals = count_mutuals(graph, 1, candidates)
    items = [(cid, graph.name_of(cid), len(shared)) for cid, shared in mutuals.items()]

    return {
        "build graph": median_ms(lambda: build_graph(users, friendships)),
        "build trie": median_ms(lambda: build_trie(users)),
        "bfs depth 2": median_ms(lambda: bfs_depth2(graph, 1)),
        "count mutuals": median_ms(lambda: count_mutuals(graph, 1, candidates)),
        "merge sort candidates": median_ms(lambda: merge_sort(items, key=lambda t: t[2])),
        "trie prefix 'User'": median_ms(lambda: trie.starts_with("User")),
        "recommend (full)": median_ms(lambda: recommend(graph, 1)),
    }


# Expected growth of each timed step, for the Performance screen and the
# report. V = users, E = friendships, d = friends of the user, C =
# people two steps away, L = total letters in all names, P = prefix length,
# K = trie nodes visited below the prefix, R = matching names. The d² and R²
# are the worst case of sorting the shared friends and the matching names.
COMPLEXITY = {
    "build graph": "O(V + E)",
    "build trie": "O(L)",
    "bfs depth 2": "O(d + sum of friends' degrees)",
    "count mutuals": "O(C · d²)",
    "merge sort candidates": "O(C log C)",
    "trie prefix 'User'": "O(P + K + R²)",
    "recommend (full)": "O(d + sum of degrees + C · d² + C log C)",
}


def run(sizes=SIZES):
    """Time every step at each size and return the results as plain data."""
    results = {n: bench_size(n) for n in sizes}
    operations = list(results[sizes[0]].keys())
    return {
        "sizes": list(sizes),
        "runs": RUNS,
        "seed": SEED,
        "friendships_per_user": FRIENDSHIPS_PER_USER,
        "operations": [
            {"name": op, "big_o": COMPLEXITY.get(op, ""), "times_ms": [round(results[n][op], 4) for n in sizes]}
            for op in operations
        ],
    }


def main():
    results = {n: bench_size(n) for n in SIZES}
    operations = list(results[SIZES[0]].keys())
    header = "operation".ljust(24) + "".join(f"n={n}".rjust(14) for n in SIZES)
    print(header)
    print("-" * len(header))
    for op in operations:
        row = op.ljust(24) + "".join(f"{results[n][op]:>13.3f}" + " " for n in SIZES)
        print(row)
    print("\nTimes are medians of", RUNS, "runs, in milliseconds. Seed", SEED, ".")


if __name__ == "__main__":
    main()
