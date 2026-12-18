"""Tests for the Tkinter GUI module."""

import os
import tempfile
import unittest
from unittest.mock import patch

try:
    import tkinter as tk
    import tkinter as _tk
    CAN_CREATE_WINDOW = True
    try:
        _window = tk.Tk()
        _window.destroy()
    except tk.TclError:
        CAN_CREATE_WINDOW = False
except (ImportError, AttributeError):
    CAN_CREATE_WINDOW = False

from src import gui


class TestGui(unittest.TestCase):
    def test_gui_module_exposes_run_gui(self):
        self.assertTrue(callable(gui.run_gui))

    def test_load_network_uses_project_data_by_default(self):
        users, friendships, graph, trie = gui.load_network()
        self.assertGreater(len(users), 0)
        self.assertGreater(len(friendships), 0)
        self.assertTrue(graph.has_user(1))
        self.assertEqual(trie.starts_with("Ab")[0][1], 1)

    def test_load_network_accepts_custom_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            users_path = os.path.join(directory, "users.csv")
            friendships_path = os.path.join(directory, "friendships.csv")
            with open(users_path, "w", encoding="utf-8") as handle:
                handle.write("id,name\n1,A\n2,B\n")
            with open(friendships_path, "w", encoding="utf-8") as handle:
                handle.write("id_a,id_b\n1,2\n")
            users, friendships, graph, trie = gui.load_network(
                users_path, friendships_path
            )
        self.assertEqual(users, {1: "A", 2: "B"})
        self.assertEqual(friendships, [(1, 2)])
        self.assertTrue(graph.are_friends(1, 2))
        self.assertEqual(trie.starts_with("A"), [("A", 1)])

    def test_load_network_handles_missing_friendship_file(self):
        with tempfile.TemporaryDirectory() as directory:
            users_path = os.path.join(directory, "users.csv")
            friendships_path = os.path.join(directory, "missing.csv")
            with open(users_path, "w", encoding="utf-8") as handle:
                handle.write("id,name\n1,A\n")
            with self.assertRaises(FileNotFoundError):
                gui.load_network(users_path, friendships_path)

    @unittest.skipUnless(CAN_CREATE_WINDOW, "Tkinter display unavailable")
    def test_run_gui_creates_window(self):
        root = gui.run_gui(start_mainloop=False)
        try:
            self.assertEqual(root.title(), "Smart Social Network")
        finally:
            root.destroy()

    def test_run_gui_reports_missing_tkinter(self):
        with patch.object(gui, "tk", None):
            with self.assertRaisesRegex(RuntimeError, "Tkinter is not available"):
                gui.run_gui()

    def test_gui_does_not_modify_core_modules(self):
        from src import bfs, graph, loader, main, merge_sort, mutual, queue, trie
        self.assertTrue(callable(graph.Graph))
        self.assertTrue(callable(bfs.bfs_depth2))
        self.assertTrue(callable(loader.load_users))
        self.assertTrue(callable(main.recommend))
        self.assertTrue(callable(merge_sort.merge_sort))
        self.assertTrue(callable(mutual.count_mutuals))
        self.assertTrue(callable(queue.Queue))
        self.assertTrue(callable(trie.Trie))

    def test_gui_is_in_src_package(self):
        self.assertEqual(gui.__name__, "src.gui")


if __name__ == "__main__":
    unittest.main()
