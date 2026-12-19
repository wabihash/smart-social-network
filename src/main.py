"""Application entry point for the Smart Social Network.

Run from the project root:
    python -m src.main          # launcher: GUI or Neon terminal menu
    python -m src.main --gui    # open the GUI using Neon data
    python -m src.main --menu   # open the Neon terminal menu
    python -m src.main --demo   # run the original CSV demonstration
    python -m src.main --dirty  # run the original dirty-CSV demonstration

The public build_graph/build_trie/recommend helpers remain available for the
existing GUI and tests. The GUI is imported lazily so headless CLI use works.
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
    """Print a CSV loader cleaning report."""
    print(f"[{title}] loaded {report['loaded']} row(s), skipped {len(report['skipped'])}")
    for line_no, reason in report["skipped"]:
        print(f"    line {line_no}: {reason}")


def build_graph(users, friendships):
    """Build the existing undirected Graph from user and friendship records."""
    graph = Graph()
    for user_id, name in users.items():
        graph.add_user(user_id, name)
    for a, b in friendships:
        graph.add_friendship(a, b)
    return graph


def build_trie(users):
    """Build the existing prefix Trie from a {user_id: name} mapping."""
    trie = Trie()
    for user_id, name in users.items():
        trie.insert(name, user_id)
    return trie


def recommend(graph, user, n=TOP_N):
    """Return top recommendations as (user_id, name, mutual_count, shared_ids)."""
    if not graph.has_user(user):
        return []
    _friends, candidates = bfs_depth2(graph, user)
    mutuals = count_mutuals(graph, user, candidates)
    items = [(cid, graph.name_of(cid), len(shared)) for cid, shared in mutuals.items()]
    ranked = top_n(merge_sort(items, key=lambda item: item[2]), n)
    return [(cid, name, count, mutuals[cid]) for cid, name, count in ranked]


def load_database_structures():
    """Load Neon records into the existing in-memory Graph and Trie."""
    from src import database

    users, friendships = database.load_network_from_database()
    return users, build_graph(users, friendships), build_trie(users)


def run_csv_demo(dirty=False):
    """Run the original CSV-based demonstration (kept for coursework/tests)."""
    prefix = "dirty_" if dirty else ""
    users_path = os.path.join(DATA_DIR, prefix + "users.csv")
    friends_path = os.path.join(DATA_DIR, prefix + "friendships.csv")

    users, user_report = load_users(users_path)
    print_report("users", user_report)
    friendships, friend_report = load_friendships(friends_path, users)
    print_report("friendships", friend_report)

    graph = build_graph(users, friendships)
    trie = build_trie(users)

    if TARGET_USER not in users:
        print(f"\nUser {TARGET_USER} not found; no recommendations.")
    else:
        print(f"\nRecommendations for {graph.name_of(TARGET_USER)} (id {TARGET_USER}):")
        recs = recommend(graph, TARGET_USER)
        if not recs:
            print("    (none)")
        for rank, (cid, name, count, shared) in enumerate(recs, start=1):
            shared_names = ", ".join(graph.name_of(sid) for sid in shared)
            print(f"    {rank}. {name} (id {cid}) - {count} mutual: {shared_names}")

    print(f"\nSearch \"{SEARCH_PREFIX}\":")
    matches = trie.starts_with(SEARCH_PREFIX)
    if not matches:
        print("    (no matches)")
    for name, user_id in matches:
        print(f"    {name} (id {user_id})")


def _pause():
    input("\nPress Enter to continue...")


def _read_int(prompt):
    value = input(prompt).strip()
    try:
        return int(value)
    except ValueError:
        print("Please enter a whole number.")
        return None


def _show_database_status(db):
    # connection_status() executes a live SELECT; returning successfully means connected.
    status = db.connection_status()
    print("DATABASE: CONNECTED")
    if status.get("database"):
        print("Database:", status["database"])
    if status.get("host"):
        print("Host:", status["host"])
    if status.get("error"):
        print("Details:", status["error"])


def _paged_display(label, fetch_page, total, render, page_size=50):
    """Display a bounded page at a time; never dump an entire large table."""
    total_rows = total()
    if total_rows == 0:
        print(f"No {label} found.")
        return
    pages = (total_rows + page_size - 1) // page_size
    page = 1
    while True:
        rows = fetch_page(page_size, (page - 1) * page_size)
        print(f"\n{label.title()} — page {page}/{pages} ({total_rows} total)")
        for row in rows:
            render(row)
        if pages == 1:
            return
        requested = _read_int("Page number (0 to return): ")
        if requested is None:
            continue
        if requested == 0:
            return
        if 1 <= requested <= pages:
            page = requested
        else:
            print(f"Choose a page from 1 to {pages}, or 0 to return.")


def _users_menu(db):
    while True:
        print("\nUSER MANAGEMENT\n1. List users (paginated)\n2. Get user\n3. Insert user\n4. Update user\n5. Delete user\n6. Search users by name prefix\n0. Back")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                _paged_display("users", db.list_users, db.count_users,
                               lambda u: print(f"{u['id']}: {u['name']}"))
            elif choice == "2":
                uid = _read_int("User ID: ")
                if uid is not None:
                    print(db.get_user(uid) or "User not found.")
            elif choice == "3":
                uid = _read_int("New user ID: ")
                if uid is not None:
                    print(db.insert_user(uid, input("Name: ").strip()))
            elif choice == "4":
                uid = _read_int("User ID: ")
                if uid is not None:
                    print("Updated." if db.update_user(uid, input("New name: ").strip()) else "User not found.")
            elif choice == "5":
                uid = _read_int("User ID to delete: ")
                if uid is not None:
                    print("Deleted (friendships cascade)." if db.delete_user(uid) else "User not found.")
            elif choice == "6":
                prefix = input("Name prefix: ").strip()
                _paged_display(f"users matching {prefix!r}",
                               lambda limit, offset: db.search_users_by_prefix(prefix, limit, offset),
                               lambda: db.count_users_by_prefix(prefix),
                               lambda u: print(f"{u['id']}: {u['name']}"))
            elif choice == "0":
                return
            else:
                print("Invalid choice.")
        except Exception as exc:
            print(f"Operation failed: {exc}")
        _pause()


def _friendships_menu(db):
    while True:
        print("\nFRIENDSHIP MANAGEMENT\n1. List friendships (paginated)\n2. Add friendship\n3. Remove friendship\n4. List a user's friends (paginated)\n5. Count a user's friends\n6. Check whether two users are friends\n7. Find mutual friends\n0. Back")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                _paged_display("friendships", db.list_friendships, db.count_friendships,
                               lambda pair: print(f"{pair[0]} <-> {pair[1]}"))
            elif choice in {"2", "3"}:
                a = _read_int("First user ID: ")
                b = _read_int("Second user ID: ")
                if a is not None and b is not None:
                    changed = db.add_friendship(a, b) if choice == "2" else db.remove_friendship(a, b)
                    print("Friendship saved." if changed else "No change (check IDs, self-links, or existing friendship).")
            elif choice == "4":
                uid = _read_int("User ID: ")
                if uid is not None:
                    _paged_display(f"friends of user {uid}",
                                   lambda limit, offset: db.list_friends(uid, limit, offset),
                                   lambda: db.count_friends(uid),
                                   lambda u: print(f"{u['id']}: {u['name']}"))
            elif choice == "5":
                uid = _read_int("User ID: ")
                if uid is not None:
                    print(f"Friend count: {db.count_friends(uid)}")
            elif choice in {"6", "7"}:
                a = _read_int("First user ID: ")
                b = _read_int("Second user ID: ")
                if a is not None and b is not None:
                    if choice == "6":
                        print("They are friends." if db.are_friends(a, b) else "They are not friends.")
                    else:
                        mutuals = db.get_mutual_friends(a, b)
                        if mutuals is None:
                            print("One or both users were not found.")
                        elif not mutuals:
                            print("No mutual friends.")
                        else:
                            print("Mutual friends:")
                            for user in mutuals:
                                print(f"{user['id']}: {user['name']}")
            elif choice == "0":
                return
            else:
                print("Invalid choice.")
        except Exception as exc:
            print(f"Operation failed: {exc}")
        _pause()


def _recommendations_menu(db):
    uid = _read_int("User ID for recommendations: ")
    if uid is None:
        return
    try:
        users, edges = db.load_two_hop_network(uid)
        if uid not in users:
            print("User not found.")
            return
        graph = build_graph(users, edges)
        rows = recommend(graph, uid, TOP_N)
        if not rows:
            print("No recommendations found.")
        for rank, (cid, name, count, shared) in enumerate(rows, 1):
            shared_names = ", ".join(graph.name_of(sid) for sid in shared)
            print(f"{rank}. {name} (id {cid}) - {count} mutual: {shared_names}")
    except Exception as exc:
        print(f"Could not generate recommendations: {exc}")


def _analytics_menu(db):
    try:
        print(f"Users: {db.count_users()}")
        print(f"Friendships: {db.count_friendships()}")
        print(f"Average friends per user: {db.average_friends():.2f}")
        print(f"Users without friends: {db.count_isolated_users()}")
        print("Most connected users:")
        for user in db.most_connected_users(limit=10):
            print(f"  {user['name']} (id {user['id']}): {user['friend_count']} friends")
    except Exception as exc:
        print(f"Analytics failed: {exc}")


def _data_menu(db):
    while True:
        print("\nDATA MANAGEMENT\n1. Import users CSV\n2. Import friendships CSV\n3. Export users CSV\n4. Export friendships CSV\n0. Back")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                path = input("CSV path: ").strip().strip('"')
                print(f"Imported {db.import_users_csv(path)} user(s).")
            elif choice == "2":
                path = input("CSV path: ").strip().strip('"')
                print(f"Imported {db.import_friendships_csv(path)} friendship(s).")
            elif choice in {"3", "4"}:
                path = input("Output CSV path: ").strip().strip('"')
                count = db.export_csv(path, friendships=(choice == "4"))
                print(f"Exported {count} row(s) to {path}.")
            elif choice == "0":
                return
            else:
                print("Invalid choice.")
        except Exception as exc:
            print(f"Data operation failed: {exc}")
        _pause()


def run_database_menu():
    """Run the interactive terminal interface backed by Neon PostgreSQL."""
    from src import database as db
    try:
        _show_database_status(db)
    except Exception as exc:
        print(f"Cannot connect to Neon: {exc}")
        return

    while True:
        print("\n========== SMART SOCIAL NETWORK ==========")
        print("1. USER MANAGEMENT")
        print("2. FRIENDSHIP MANAGEMENT")
        print("3. RECOMMENDATIONS")
        print("4. NETWORK ANALYTICS")
        print("5. DATA MANAGEMENT")
        print("6. SYSTEM STATUS")
        print("0. BACK TO LAUNCHER")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            _users_menu(db)
        elif choice == "2":
            _friendships_menu(db)
        elif choice == "3":
            _recommendations_menu(db)
            _pause()
        elif choice == "4":
            _analytics_menu(db)
            _pause()
        elif choice == "5":
            _data_menu(db)
        elif choice == "6":
            _show_database_status(db)
            _pause()
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


def run_gui():
    """Launch the Tkinter GUI, populated from Neon rather than CSV."""
    from src.gui import run_gui as launch_gui
    launch_gui(source="database")


def launcher():
    """Offer both front ends without importing Tkinter until requested."""
    while True:
        print("\n========== SMART SOCIAL NETWORK ==========")
        print("1. OPEN GRAPHICAL INTERFACE (GUI - Neon)")
        print("2. OPEN TERMINAL DATABASE MENU (Neon)")
        print("3. RUN CSV DEMONSTRATION")
        print("4. RUN DIRTY CSV DEMONSTRATION")
        print("0. EXIT")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            try:
                run_gui()
            except Exception as exc:
                print(f"Could not open GUI: {exc}")
                _pause()
        elif choice == "2":
            run_database_menu()
        elif choice == "3":
            run_csv_demo(dirty=False)
            _pause()
        elif choice == "4":
            run_csv_demo(dirty=True)
            _pause()
        elif choice == "0":
            print("Goodbye.")
            return
        else:
            print("Invalid choice.")


def main(argv=None):
    # Explicit [] is retained as the old CSV-demo behavior for existing tests.
    # Running as a module calls main() with argv=None and opens the launcher.
    if argv is None:
        argv = sys.argv[1:]
        if not argv:
            launcher()
            return
    if "--gui" in argv:
        run_gui()
    elif "--menu" in argv:
        run_database_menu()
    elif "--dirty" in argv:
        run_csv_demo(dirty=True)
    elif "--demo" in argv or not argv:
        run_csv_demo(dirty=False)
    elif "--help" in argv or "-h" in argv:
        print("Usage: python -m src.main [--gui | --menu | --demo | --dirty]")
    else:
        print("Unknown option. Use --help for usage.")


if __name__ == "__main__":
    main()
