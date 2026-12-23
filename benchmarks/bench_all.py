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


def make_network(n, seed=SEED, per_user=FRIENDSHIPS_PER_USER):
    """Return (users, friendships) for n users.

    It adds n * per_user random friendships. Each one counts for both people,
    so with the usual 5 the average user ends up with about 10 friends.
    """
    rng = random.Random(seed)
    users = {i: f"User {i:05d}" for i in range(1, n + 1)}
    friendships = []
    for _ in range(n * per_user):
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


def bench_size(n, per_user=FRIENDSHIPS_PER_USER):
    users, friendships = make_network(n, per_user=per_user)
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


# The second test: the number of users stays the same and only the number of
# friends grows. The trie steps are left out, because names don't depend on
# friendships.
FRIENDS_TEST_USERS = 10000
FRIENDS_PER_USER = [10, 50, 100]
FRIENDS_TEST_STEPS = [
    "build graph",
    "bfs depth 2",
    "count mutuals",
    "merge sort candidates",
    "recommend (full)",
]


def run_friends(friends=FRIENDS_PER_USER, users=FRIENDS_TEST_USERS):
    """Time the friendship steps for a growing number of friends per user."""
    # Each friendship counts for both people, so f friends need f / 2 each.
    results = {f: bench_size(users, per_user=f // 2) for f in friends}
    return {
        "users": users,
        "friends": list(friends),
        "runs": RUNS,
        "seed": SEED,
        "operations": [
            {"name": op, "big_o": COMPLEXITY[op], "times_ms": [round(results[f][op], 4) for f in friends]}
            for op in FRIENDS_TEST_STEPS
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

    more = run_friends()
    print(f"\nSame {more['users']} users, more friends per user:\n")
    header = "operation".ljust(24) + "".join(f"friends={f}".rjust(14) for f in more["friends"])
    print(header)
    print("-" * len(header))
    for op in more["operations"]:
        print(op["name"].ljust(24) + "".join(f"{t:>13.3f} " for t in op["times_ms"]))


if __name__ == "__main__":
    main()
