"""Tkinter graphical interface for the Smart Social Network."""

import os

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ImportError:
    tk = None
    messagebox = None
    ttk = None

from src.bfs import bfs_depth2
from src.graph import Graph
from src.loader import load_friendships, load_users
from src.main import build_graph, build_trie, recommend


DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
)


def load_network(users_path=None, friendships_path=None):
    """Load a clean network and return users, friendships, graph, and trie."""
    users_path = users_path or os.path.join(DATA_DIR, "users.csv")
    friendships_path = friendships_path or os.path.join(
        DATA_DIR, "friendships.csv"
    )
    users, _ = load_users(users_path)
    friendships, _ = load_friendships(friendships_path, users)
    return users, friendships, build_graph(users, friendships), build_trie(users)


def run_gui(users_path=None, friendships_path=None, start_mainloop=True):
    """Create and run the Smart Social Network Tkinter window."""
    if tk is None:
        raise RuntimeError("Tkinter is not available")

    users, friendships, graph, trie = load_network(
        users_path=users_path,
        friendships_path=friendships_path,
    )
    root = tk.Tk()
    root.title("Smart Social Network")
    root.geometry("720x520")

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)

    user_label = ttk.Label(frame, text="User ID:")
    user_label.grid(row=0, column=0, sticky="w")
    user_entry = ttk.Entry(frame, width=12)
    user_entry.insert(0, "1")
    user_entry.grid(row=0, column=1, sticky="w", padx=(8, 16))

    prefix_label = ttk.Label(frame, text="Name prefix:")
    prefix_label.grid(row=0, column=2, sticky="w")
    prefix_entry = ttk.Entry(frame, width=24)
    prefix_entry.grid(row=0, column=3, sticky="w", padx=(8, 16))

    recommendations = tk.Text(frame, width=55, height=12, state="disabled")
    recommendations.grid(row=2, column=0, columnspan=4, sticky="nsew", pady=(12, 8))
    search_results = tk.Text(frame, width=55, height=7, state="disabled")
    search_results.grid(row=3, column=0, columnspan=4, sticky="nsew")

    def set_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def show_recommendations():
        text = user_entry.get().strip()
        try:
            user_id = int(text)
        except ValueError:
            set_text(recommendations, "Please enter a valid integer user ID.")
            return
        if not graph.has_user(user_id):
            set_text(recommendations, "User ID not found.")
            return

        lines = [
            "Recommendations for "
            f"{graph.name_of(user_id)} (id {user_id}):"
        ]
        recs = recommend(graph, user_id)
        if not recs:
            lines.append("(none)")
        for rank, (candidate_id, name, count, shared) in enumerate(recs, 1):
            shared_names = ", ".join(
                graph.name_of(friend_id) for friend_id in shared
            )
            lines.append(
                f"{rank}. {name} (id {candidate_id}) - "
                f"{count} mutual: {shared_names}"
            )
        set_text(recommendations, "\n".join(lines))

    def show_search():
        prefix = prefix_entry.get()
        matches = trie.starts_with(prefix)
        if not matches:
            set_text(search_results, "(no matches)")
            return
        set_text(
            search_results,
            "\n".join(
                f"{name} (id {user_id})" for name, user_id in matches
            ),
        )

    recommend_button = ttk.Button(
        frame, text="Recommend", command=show_recommendations
    )
    recommend_button.grid(row=1, column=0, sticky="w", pady=(8, 0))
    search_button = ttk.Button(frame, text="Search", command=show_search)
    search_button.grid(row=1, column=1, sticky="w", pady=(8, 0))

    frame.rowconfigure(2, weight=1)
    frame.rowconfigure(3, weight=1)
    frame.columnconfigure(3, weight=1)

    show_recommendations()
    show_search()
    if start_mainloop:
        root.mainloop()
    return root


if __name__ == "__main__":
    run_gui()
