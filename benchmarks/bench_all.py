"""Phase 3 timing: measure the main operations at several input sizes.

Run from the project root, on the presenting laptop:
    python -m benchmarks.bench_all

Each size builds a random network with a fixed seed, then times each step.
Each step runs three times and the median is reported, in milliseconds.
"""

import math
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


def trie_nodes_below(trie, prefix):
    """Count the trie nodes a prefix search visits below the prefix."""
    node = trie.root
    for char in prefix.lower():
        node = node["children"][char]
    stack, nodes = [node], 0
    while stack:
        nodes += 1
        stack.extend(stack.pop()["children"].values())
    return nodes


def theory_steps(users, friendships, graph, trie, mutuals):
    """Fill each Big-O formula with the real numbers of this network.

    The result is a number of steps, not a time. Only its growth from one size
    to the next is compared with the measured times. Two formulas in COMPLEXITY
    are worst cases that this data never reaches, so the real case is counted:
      - count mutuals: C * d checks, then s² to sort the s friends that a
        candidate really shares (the worst case has s = d).
      - trie prefix: the names come out already in order, so the insertion
        sort needs R steps, not R².
    """
    friends = graph.friends_of(1)
    d, c = len(friends), len(mutuals)
    bfs = d + sum(len(graph.friends_of(f)) for f in friends)
    counting = c * d + sum(len(shared) ** 2 for shared in mutuals.values())
    sorting = c * math.log2(c) if c > 1 else c
    return {
        "build graph": len(users) + len(friendships),
        "build trie": sum(len(name) for name in users.values()),
        "bfs depth 2": bfs,
        "count mutuals": counting,
        "merge sort candidates": round(sorting),
        "trie prefix 'User'": len("User") + trie_nodes_below(trie, "User") + len(users),
        "recommend (full)": round(bfs + counting + sorting),
    }


def measure(n, per_user=FRIENDSHIPS_PER_USER):
    """Time every step on one network, and count the steps Big-O predicts."""
    users, friendships = make_network(n, per_user=per_user)
    graph = build_graph(users, friendships)
    trie = build_trie(users)
    friends, candidates = bfs_depth2(graph, 1)
    mutuals = count_mutuals(graph, 1, candidates)
    items = [(cid, graph.name_of(cid), len(shared)) for cid, shared in mutuals.items()]

    times = {
        "build graph": median_ms(lambda: build_graph(users, friendships)),
        "build trie": median_ms(lambda: build_trie(users)),
        "bfs depth 2": median_ms(lambda: bfs_depth2(graph, 1)),
        "count mutuals": median_ms(lambda: count_mutuals(graph, 1, candidates)),
        "merge sort candidates": median_ms(lambda: merge_sort(items, key=lambda t: t[2])),
        "trie prefix 'User'": median_ms(lambda: trie.starts_with("User")),
        "recommend (full)": median_ms(lambda: recommend(graph, 1)),
    }
    # Counted after the timing, so it can't slow the timed steps down.
    return {
        "times": times,
        "steps": theory_steps(users, friendships, graph, trie, mutuals),
        "user": {"friends": len(friends), "candidates": len(candidates)},
    }


def bench_size(n, per_user=FRIENDSHIPS_PER_USER):
    """Return only the median time of every step, in milliseconds."""
    return measure(n, per_user)["times"]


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


def operation_rows(results, names):
    """One row per operation: its Big-O, median times and predicted steps."""
    return [
        {
            "name": op,
            "big_o": COMPLEXITY[op],
            "times_ms": [round(r["times"][op], 4) for r in results],
            "steps": [r["steps"][op] for r in results],
        }
        for op in names
    ]


def run(sizes=SIZES):
    """Time every step at each size and return the results as plain data."""
    results = [measure(n) for n in sizes]
    return {
        "sizes": list(sizes),
        "runs": RUNS,
        "seed": SEED,
        "friendships_per_user": FRIENDSHIPS_PER_USER,
        "timed_user": [r["user"] for r in results],
        "operations": operation_rows(results, results[0]["times"]),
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
    results = [measure(users, per_user=f // 2) for f in friends]
    return {
        "users": users,
        "friends": list(friends),
        "runs": RUNS,
        "seed": SEED,
        "timed_user": [r["user"] for r in results],
        "operations": operation_rows(results, FRIENDS_TEST_STEPS),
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
