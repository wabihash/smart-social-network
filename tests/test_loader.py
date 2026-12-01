"""Tests for src/loader.py (owner: Rebira)."""

import os
import unittest

from src.loader import load_friendships, load_users

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


class TestLoader(unittest.TestCase):
    def test_load_clean_users(self):
        users, report = load_users(os.path.join(DATA, "users.csv"))
        self.assertEqual(len(users), 5)
        self.assertEqual(users[1], "Abel Tadesse")
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(report["skipped"], [])

    # TODO edge cases (use data/dirty_users.csv and data/dirty_friendships.csv):
    # - blank / whitespace-only name is skipped and reported
    # - names are stripped of surrounding whitespace
    # - non-integer id is skipped
    # - duplicate user id keeps the first row
    # - duplicate friendship (1,2 twice) is skipped
    # - reversed duplicate (2,1 after 1,2) is skipped
    # - self-link (4,4) is skipped
    # - unknown user id (1,99) is skipped
    # - friendship to a user dropped during cleaning (6,1) is skipped
    # - empty file / header only -> empty result, no crash
    # - load_friendships on clean data returns exactly 5 pairs
