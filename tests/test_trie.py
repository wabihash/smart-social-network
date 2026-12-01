"""Tests for src/trie.py (owner: Sabah)."""

import unittest

from src.trie import Trie


class TestTrie(unittest.TestCase):
    def test_case_insensitive_prefix(self):
        t = Trie()
        t.insert("Abel Tadesse", 1)
        t.insert("Ruth Kebede", 2)
        self.assertEqual(t.starts_with("ab"), [("Abel Tadesse", 1)])

    # TODO edge cases:
    # - prefix with no matches -> []
    # - empty prefix returns all names
    # - "AB", "ab", "Ab" give identical results
    # - two users with the same name are both returned
    # - one name is a prefix of another ("Abe" and "Abel Tadesse")
    # - prefix containing a space ("Abel T")
    # - results are in alphabetical order
    # - original casing is preserved in results
