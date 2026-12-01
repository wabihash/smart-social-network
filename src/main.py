"""Entry point: load data, clean it, build graph + trie, print recommendations and a search.

Owner: Sara

Run from the project root:
    python -m src.main            # clean data
    python -m src.main --dirty    # dirty test data
"""

import os
import sys

from src.bfs import bfs_depth2
from src.graph import Graph
from src.loader import load_friendships, load_users
from src.merge_sort import merge_sort, top_n
from src.mutual import count_mutuals
from src.trie import Trie

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

TARGET_USER = 1
SEARCH_PREFIX = "Ab"
TOP_N = 5


def print_report(title, report):
    """Print a loader cleaning report."""
    print(f"[{title}] loaded {report['loaded']} row(s), skipped {len(report['skipped'])}")
    for line_no, reason in report["skipped"]:
        print(f"    line {line_no}: {reason}")


def build_graph(users, friendships):
    """Create a Graph from cleaned users and friendships."""
    graph = Graph()
    for user_id, name in users.items():
        graph.add_user(user_id, name)
    for a, b in friendships:
        graph.add_friendship(a, b)
    return graph


def build_trie(users):
    """Create a Trie containing every user's name."""
    trie = Trie()
    for user_id, name in users.items():
        trie.insert(name, user_id)
    return trie


def recommend(graph, user, n=TOP_N):
    """Return the top-n recommendations as (user_id, name, mutual_count, shared_ids)."""
    _friends, candidates = bfs_depth2(graph, user)
    mutuals = count_mutuals(graph, user, candidates)
    items = [(cid, graph.name_of(cid), len(shared)) for cid, shared in mutuals.items()]
    ranked = top_n(merge_sort(items, key=lambda t: t[2]), n)
    return [(cid, name, count, mutuals[cid]) for cid, name, count in ranked]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    prefix = "dirty_" if "--dirty" in argv else ""
    users_path = os.path.join(DATA_DIR, prefix + "users.csv")
    friends_path = os.path.join(DATA_DIR, prefix + "friendships.csv")

    # 1. Load + clean
    users, user_report = load_users(users_path)
    print_report("users", user_report)
    friendships, friend_report = load_friendships(friends_path, users)
    print_report("friendships", friend_report)

    # 2. Build structures
    graph = build_graph(users, friendships)
    trie = build_trie(users)

    # 3. Recommendations
    if TARGET_USER not in users:
        print(f"\nUser {TARGET_USER} not found; no recommendations.")
    else:
        print(f"\nRecommendations for {graph.name_of(TARGET_USER)} (id {TARGET_USER}):")
        recs = recommend(graph, TARGET_USER)
        if not recs:
            print("    (none)")
        for rank, (cid, name, count, shared) in enumerate(recs, start=1):
            shared_names = ", ".join(graph.name_of(s) for s in shared)
            print(f"    {rank}. {name} (id {cid}) - {count} mutual: {shared_names}")

    # 4. Search
    print(f"\nSearch \"{SEARCH_PREFIX}\":")
    matches = trie.starts_with(SEARCH_PREFIX)
    if not matches:
        print("    (no matches)")
    for name, user_id in matches:
        print(f"    {name} (id {user_id})")


if __name__ == "__main__":
    main()
