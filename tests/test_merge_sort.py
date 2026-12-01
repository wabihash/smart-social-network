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

    def test_empty_list(self):
        self.assertEqual(merge_sort([], lambda t: t[2]), [])

    def test_single_item(self):
        self.assertEqual(merge_sort([(1, "Abel", 2)], lambda t: t[2]),
                         [(1, "Abel", 2)])

    def test_already_sorted(self):
        items = [(1, "A", 3), (2, "B", 2), (3, "C", 1)]
        self.assertEqual(merge_sort(items, lambda t: t[2]), items)

    def test_reverse_sorted(self):
        items = [(3, "C", 1), (2, "B", 2), (1, "A", 3)]
        self.assertEqual(merge_sort(items, lambda t: t[2]),
                         [(1, "A", 3), (2, "B", 2), (3, "C", 1)])

    def test_all_equal_key_sorted_by_name(self):
        items = [(3, "Zed", 2), (1, "Abel", 2), (2, "Mimi", 2)]
        names = [t[1] for t in merge_sort(items, lambda t: t[2])]
        self.assertEqual(names, ["Abel", "Mimi", "Zed"])

    def test_input_not_modified(self):
        items = [(3, "C", 1), (1, "A", 3)]
        merge_sort(items, lambda t: t[2])
        self.assertEqual(items, [(3, "C", 1), (1, "A", 3)])

    def test_top_n_larger_than_list(self):
        items = [(1, "A", 3), (2, "B", 2)]
        self.assertEqual(top_n(items, 10), items)

    def test_top_n_zero_and_negative(self):
        items = [(1, "A", 3), (2, "B", 2)]
        self.assertEqual(top_n(items, 0), [])
        self.assertEqual(top_n(items, -1), [])

    def test_large_random_list_matches_reference(self):
        import random
        random.seed(1)
        items = [(i, "N%03d" % random.randint(0, 50), random.randint(0, 10))
                 for i in range(200)]
        expected = sorted(items, key=lambda t: (-t[2], t[1]))  # test only
        self.assertEqual(merge_sort(items, lambda t: t[2]), expected)