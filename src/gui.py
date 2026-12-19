"""Tkinter window for the recommender: pick a user, see suggestions, search names.

Owner: Sara (recommendation screen), Sabah (name search)

Run from the project root:
    python -m src.gui              # clean data
    python -m src.gui --dirty      # dirty test data

The data and logic live in plain functions so they can be tested without a window.
Tkinter is imported only inside run_gui(), so the test suite runs without it.
"""

import os
import sys

from src.main import DATA_DIR, TOP_N, build_graph, build_trie, recommend
from src.loader import load_friendships, load_users


def load_all(dirty=False, data_dir=DATA_DIR, source="csv"):
    """Load network data from CSV (default, for existing tests) or Neon.

    Returns (users, graph, trie, reports). Database mode returns an empty
    reports list because PostgreSQL already stores validated records.
    """
    if source == "database":
        from src.database import load_network_from_database
        users, friendships = load_network_from_database()
        graph = build_graph(users, friendships)
        trie = build_trie(users)
        return users, graph, trie, []
    if source != "csv":
        raise ValueError("source must be 'csv' or 'database'")

    prefix = "dirty_" if dirty else ""
    users, user_report = load_users(os.path.join(data_dir, prefix + "users.csv"))
    friendships, friend_report = load_friendships(
        os.path.join(data_dir, prefix + "friendships.csv"), users
    )
    graph = build_graph(users, friendships)
    trie = build_trie(users)
    return users, graph, trie, [user_report, friend_report]


def recommendations_for(graph, user_id, n=TOP_N):
    """Return a list of display rows: (rank, name, mutual_count, shared_names)."""
    rows = []
    for rank, (cid, name, count, shared) in enumerate(recommend(graph, user_id, n), start=1):
        shared_names = ", ".join(graph.name_of(s) for s in shared)
        rows.append((rank, name, count, shared_names))
    return rows


def search_names(trie, prefix):
    """Return (name, id) pairs whose names start with prefix, A to Z. Empty prefix gives all."""
    return trie.starts_with(prefix)


def run_gui(dirty=False, source="csv"):
    """Open the window. Use source="database" to display live Neon data."""
    import tkinter as tk
    from tkinter import ttk

    users, graph, trie, _reports = load_all(dirty=dirty, source=source)
    user_ids = sorted(users)
    labels = [f"{users[uid]} (id {uid})" for uid in user_ids]

    root = tk.Tk()
    root.title("Smart Social Network")
    root.geometry("560x420")

    top = ttk.Frame(root, padding=10)
    top.pack(fill="x")
    ttk.Label(top, text="User:").pack(side="left")
    user_box = ttk.Combobox(top, values=labels, state="readonly", width=34)
    if user_ids:
        user_box.current(0)
    user_box.pack(side="left", padx=6)

    rec_frame = ttk.LabelFrame(root, text="Recommendations", padding=10)
    rec_frame.pack(fill="both", expand=True, padx=10)
    rec_list = tk.Listbox(rec_frame, height=8)
    rec_list.pack(fill="both", expand=True)

    search_frame = ttk.LabelFrame(root, text="Search by name", padding=10)
    search_frame.pack(fill="both", expand=True, padx=10, pady=(8, 10))
    query = tk.StringVar()
    entry = ttk.Entry(search_frame, textvariable=query)
    entry.pack(fill="x")
    match_list = tk.Listbox(search_frame, height=6)
    match_list.pack(fill="both", expand=True, pady=(6, 0))

    def selected_user_id():
        index = user_box.current()
        return user_ids[index] if index >= 0 else None

    def show_recommendations(_event=None):
        rec_list.delete(0, "end")
        uid = selected_user_id()
        if uid is None:
            return
        rows = recommendations_for(graph, uid)
        if not rows:
            rec_list.insert("end", "(no suggestions)")
        for rank, name, count, shared in rows:
            rec_list.insert("end", f"{rank}. {name} - {count} mutual: {shared}")

    def show_matches(*_args):
        match_list.delete(0, "end")
        matches = search_names(trie, query.get().strip())
        if not matches:
            match_list.insert("end", "(no matches)")
        for name, uid in matches:
            match_list.insert("end", f"{name} (id {uid})")

    user_box.bind("<<ComboboxSelected>>", show_recommendations)
    query.trace_add("write", show_matches)
    show_recommendations()
    show_matches()
    root.mainloop()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    run_gui(dirty="--dirty" in argv)


if __name__ == "__main__":
    main()
