"""Tests for src/merge_sort.py (owner: Melat)."""

import unittest

from src.merge_sort import merge_sort, top_n


class TestMergeSort(unittest.TestCase):
    def test_descending_with_name_tiebreak(self):
        items = [(5, "Dawit Alemu", 1), (4, "Selam Bekele", 2), (3, "Liya Daniel", 1)]
        result = merge_sort(items, key=lambda t: t[2])
        self.assertEqual(result, [(4, "Selam Bekele", 2),
                                  (5, "Dawit Alemu", 1),
                                  (3, "Liya Daniel", 1)])

    # TODO edge cases:
    # - empty list -> []
    # - single item
    # - already sorted / reverse sorted input
    # - all items with equal key -> purely alphabetical by name
    # - input list is not modified
    # - top_n with n larger than len(items), n == 0, negative n
    # - large random list matches expected order (compare with a reference
    #   in the TEST only; sorted() must not be used in src/merge_sort.py)
