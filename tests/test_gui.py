"""Tests for the GUI's data helpers (no window needed) and a window smoke test (skipped without Tkinter)."""

import unittest

from src.gui import load_all, recommendations_for, search_names


class TestLoadAll(unittest.TestCase):
    def test_clean_data_loads_five_users(self):
        users, graph, trie, reports = load_all()
        self.assertEqual(len(users), 5)
        self.assertEqual(graph.name_of(1), "Abel Tadesse")
        self.assertEqual(len(reports), 2)

    def test_dirty_data_reports_skipped_rows(self):
        users, _graph, _trie, reports = load_all(dirty=True)
        self.assertEqual(len(users), 5)
        self.assertEqual(len(reports[1]["skipped"]), 5)


class TestRecommendationsFor(unittest.TestCase):
    def test_abel_gets_selam_then_dawit(self):
        _users, graph, _trie, _reports = load_all()
        rows = recommendations_for(graph, 1)
        self.assertEqual(rows[0], (1, "Selam Bekele", 2, "Ruth Kebede, Liya Daniel"))
        self.assertEqual(rows[1], (2, "Dawit Alemu", 1, "Ruth Kebede"))

    def test_user_with_no_candidates_gets_empty_list(self):
        _users, graph, _trie, _reports = load_all()
        self.assertEqual(recommendations_for(graph, 99), [])


class TestSearchNames(unittest.TestCase):
    def test_prefix_finds_abel(self):
        _users, _graph, trie, _reports = load_all()
        self.assertEqual(search_names(trie, "Ab"), [("Abel Tadesse", 1)])

    def test_search_ignores_case(self):
        _users, _graph, trie, _reports = load_all()
        self.assertEqual(search_names(trie, "ab"), [("Abel Tadesse", 1)])

    def test_unknown_prefix_gives_empty_list(self):
        _users, _graph, trie, _reports = load_all()
        self.assertEqual(search_names(trie, "Zz"), [])


class TestWindowSmoke(unittest.TestCase):
    def test_window_opens_and_closes(self):
        try:
            import tkinter
        except ImportError:
            self.skipTest("Tkinter is not installed")
        from src import gui

        original_mainloop = tkinter.Tk.mainloop

        def close_immediately(self, *args, **kwargs):
            self.update()
            self.destroy()

        tkinter.Tk.mainloop = close_immediately
        try:
            gui.run_gui()
        except tkinter.TclError:
            self.skipTest("no display available")
        finally:
            tkinter.Tk.mainloop = original_mainloop


if __name__ == "__main__":
    unittest.main()
