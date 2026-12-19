"""Integration tests for src/main.py (owner: Sara)."""

import io
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout

from src import main


class TestMain(unittest.TestCase):

    def test_run_gui_passes_database_source(self):
        with patch("src.gui.run_gui") as gui_runner:
            main.run_gui()
        gui_runner.assert_called_once_with(source="database")

    # Test 1: Abel gets the correct recommendations in the correct order.
    def test_recommendations_for_abel(self):
        buf = io.StringIO()

        with redirect_stdout(buf):
            main.main([])

        output = buf.getvalue()

        self.assertIn(
            "1. Selam Bekele (id 4) - 2 mutual",
            output
        )

        self.assertIn(
            "2. Dawit Alemu (id 5) - 1 mutual",
            output
        )

    # Test 2: Searching "Ab" finds Abel Tadesse.
    def test_search_finds_abel(self):
        buf = io.StringIO()

        with redirect_stdout(buf):
            main.main([])

        output = buf.getvalue()

        search_section = output.split('Search "Ab":', 1)[1]

        self.assertIn(
            "Abel Tadesse (id 1)",
            search_section
        )

    # Test 3: Dirty data produces the same recommendations as clean data.
    def test_dirty_data_gives_same_recommendations(self):
        clean_buf = io.StringIO()
        dirty_buf = io.StringIO()

        with redirect_stdout(clean_buf):
            main.main([])

        with redirect_stdout(dirty_buf):
            main.main(["--dirty"])

        clean_recommendations = [
            line.strip()
            for line in clean_buf.getvalue().splitlines()
            if "mutual:" in line
        ]

        dirty_recommendations = [
            line.strip()
            for line in dirty_buf.getvalue().splitlines()
            if "mutual:" in line
        ]

        self.assertEqual(
            clean_recommendations,
            dirty_recommendations
        )

    # Test 4: Dirty data reports skipped rows correctly.
    def test_dirty_run_reports_skipped_rows(self):
        buf = io.StringIO()

        with redirect_stdout(buf):
            main.main(["--dirty"])

        out = buf.getvalue()

        self.assertIn(
            "[users] loaded 5 row(s), skipped 1",
            out
        )

        self.assertIn(
            "[friendships] loaded 5 row(s), skipped 5",
            out
        )

        self.assertIn("blank name", out)
        self.assertIn("duplicate friendship", out)
        self.assertIn("self-link", out)
        self.assertIn("unknown user id", out)


if __name__ == "__main__":
    unittest.main()
