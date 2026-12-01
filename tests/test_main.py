"""Integration tests for src/main.py (owners: Sara / integration: Wabi)."""

import io
import unittest
from contextlib import redirect_stdout

from src import main


class TestMain(unittest.TestCase):
    def test_clean_run_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            main.main([])
        out = buf.getvalue()
        self.assertIn("1. Selam Bekele (id 4) - 2 mutual", out)
        self.assertIn("2. Dawit Alemu (id 5) - 1 mutual", out)
        self.assertIn("Abel Tadesse (id 1)", out)

    # TODO edge cases:
    # - --dirty run gives the SAME recommendations as the clean run
    # - --dirty run reports every skipped row (blank name, dups, self-link, unknown id)
    # - recommend() for a user with no friends returns []
    # - recommend() respects TOP_N
    # - search prefix with no matches prints "(no matches)"
