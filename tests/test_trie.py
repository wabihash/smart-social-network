"""Tests for the Trie. Owner: Sabah."""

import unittest

from src.trie import Trie


class TestTrie(unittest.TestCase):
    def test_empty_trie(self):
        t = Trie()
        self.assertEqual(t.starts_with("a"), [])

    def test_empty_prefix_returns_all(self):
        t = Trie()
        t.insert("Abel Tadesse", 1)
        t.insert("Dawit Bekele", 2)
        self.assertEqual(
            t.starts_with(""),
            [("Abel Tadesse", 1), ("Dawit Bekele", 2)],
        )

    def test_no_match(self):
        t = Trie()
        t.insert("Abel Tadesse", 1)
        self.assertEqual(t.starts_with("zzz"), [])

    def test_mixed_case(self):
        t = Trie()
        t.insert("Abel Tadesse", 1)
        self.assertEqual(t.starts_with("ab"), [("Abel Tadesse", 1)])
        self.assertEqual(t.starts_with("AB"), [("Abel Tadesse", 1)])
        self.assertEqual(t.starts_with("Ab"), [("Abel Tadesse", 1)])

    def test_abel_and_abigail(self):
        t = Trie()
        t.insert("Abigail", 2)
        t.insert("Abel Tadesse", 1)
        self.assertEqual(
            t.starts_with("Ab"),
            [("Abel Tadesse", 1), ("Abigail", 2)],
        )

    def test_duplicate_names(self):
        t = Trie()
        t.insert("Abel Tadesse", 1)
        t.insert("Abel Tadesse", 5)
        self.assertEqual(
            t.starts_with("ab"),
            [("Abel Tadesse", 1), ("Abel Tadesse", 5)],
        )


if __name__ == "__main__":
    unittest.main()