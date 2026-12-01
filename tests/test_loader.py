"""Tests for src/loader.py (owner: Rebira)."""

import os
import shutil
import tempfile
import unittest

from src.loader import load_friendships, load_users

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

CLEAN_USERS = {1: "Abel Tadesse", 2: "Ruth Kebede", 3: "Liya Daniel",
               4: "Selam Bekele", 5: "Dawit Alemu"}
CLEAN_PAIRS = [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]


class TempCSVMixin:
    """Helpers to write small CSV files into a temporary folder."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write_csv(self, text, name="data.csv", encoding="utf-8"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", newline="", encoding=encoding) as f:
            f.write(text)
        return path


class TestLoadUsers(TempCSVMixin, unittest.TestCase):
    def test_load_clean_users(self):
        users, report = load_users(os.path.join(DATA, "users.csv"))
        self.assertEqual(len(users), 5)
        self.assertEqual(users[1], "Abel Tadesse")
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(report["skipped"], [])

    def test_dirty_users_blank_name_skipped_and_reported(self):
        # data/dirty_users.csv line 7 is "6," (blank name).
        users, report = load_users(os.path.join(DATA, "dirty_users.csv"))
        self.assertEqual(users, CLEAN_USERS)
        self.assertNotIn(6, users)
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(len(report["skipped"]), 1)
        line_no, reason = report["skipped"][0]
        self.assertEqual(line_no, 7)
        self.assertIn("blank name", reason)

    def test_whitespace_only_name_skipped(self):
        path = self.write_csv("id,name\n1,Abel\n2,   \n")
        users, report = load_users(path)
        self.assertEqual(users, {1: "Abel"})
        self.assertEqual(report["skipped"][0][0], 3)
        self.assertIn("blank name", report["skipped"][0][1])

    def test_names_are_stripped(self):
        path = self.write_csv("id,name\n1,  Abel Tadesse  \n 2 ,Ruth\n")
        users, _ = load_users(path)
        self.assertEqual(users, {1: "Abel Tadesse", 2: "Ruth"})

    def test_non_integer_id_skipped(self):
        path = self.write_csv("id,name\nabc,Abel\n1.5,Ruth\n,Liya\n3,Selam\n")
        users, report = load_users(path)
        self.assertEqual(users, {3: "Selam"})
        self.assertEqual([line for line, _ in report["skipped"]], [2, 3, 4])
        for _, reason in report["skipped"]:
            self.assertIn("invalid id", reason)

    def test_duplicate_id_keeps_first(self):
        path = self.write_csv("id,name\n1,Abel\n1,Someone Else\n")
        users, report = load_users(path)
        self.assertEqual(users, {1: "Abel"})
        self.assertEqual(report["loaded"], 1)
        self.assertEqual(report["skipped"][0][0], 3)
        self.assertIn("duplicate", report["skipped"][0][1])

    def test_wrong_number_of_columns_skipped(self):
        path = self.write_csv("id,name\n1\n2,Ruth,extra\n3,Liya\n")
        users, report = load_users(path)
        self.assertEqual(users, {3: "Liya"})
        self.assertEqual([line for line, _ in report["skipped"]], [2, 3])

    def test_quoted_name_with_comma(self):
        path = self.write_csv('id,name\n1,"Tadesse, Abel"\n')
        users, report = load_users(path)
        self.assertEqual(users, {1: "Tadesse, Abel"})
        self.assertEqual(report["skipped"], [])

    def test_empty_file(self):
        users, report = load_users(self.write_csv(""))
        self.assertEqual(users, {})
        self.assertEqual(report, {"loaded": 0, "skipped": []})

    def test_header_only(self):
        users, report = load_users(self.write_csv("id,name\n"))
        self.assertEqual(users, {})
        self.assertEqual(report, {"loaded": 0, "skipped": []})

    def test_blank_lines_ignored_and_line_numbers_still_correct(self):
        path = self.write_csv("id,name\n1,Abel\n\n3,\n")
        users, report = load_users(path)
        self.assertEqual(users, {1: "Abel"})
        self.assertEqual(report["skipped"][0][0], 4)

    def test_excel_bom_is_handled(self):
        path = self.write_csv("id,name\n1,Abel\n", encoding="utf-8-sig")
        users, report = load_users(path)
        self.assertEqual(users, {1: "Abel"})
        self.assertEqual(report["skipped"], [])

    def test_report_format(self):
        _, report = load_users(os.path.join(DATA, "dirty_users.csv"))
        self.assertEqual(set(report), {"loaded", "skipped"})
        self.assertIsInstance(report["loaded"], int)
        self.assertIsInstance(report["skipped"], list)
        for item in report["skipped"]:
            self.assertIsInstance(item, tuple)
            self.assertEqual(len(item), 2)
            self.assertIsInstance(item[0], int)
            self.assertIsInstance(item[1], str)


class TestLoadFriendships(TempCSVMixin, unittest.TestCase):
    def test_clean_friendships_exactly_five_pairs(self):
        pairs, report = load_friendships(os.path.join(DATA, "friendships.csv"), CLEAN_USERS)
        self.assertEqual(pairs, CLEAN_PAIRS)
        self.assertEqual(report, {"loaded": 5, "skipped": []})

    def test_dirty_friendships_give_same_pairs_as_clean(self):
        users, _ = load_users(os.path.join(DATA, "dirty_users.csv"))
        pairs, report = load_friendships(os.path.join(DATA, "dirty_friendships.csv"), users)
        self.assertEqual(pairs, CLEAN_PAIRS)
        self.assertEqual(report["loaded"], 5)
        self.assertEqual([line for line, _ in report["skipped"]], [7, 8, 9, 10, 11])

    def dirty_reasons(self):
        users, _ = load_users(os.path.join(DATA, "dirty_users.csv"))
        _, report = load_friendships(os.path.join(DATA, "dirty_friendships.csv"), users)
        return dict(report["skipped"])

    def test_duplicate_friendship_skipped(self):
        self.assertIn("duplicate", self.dirty_reasons()[7])     # 1,2 again

    def test_reversed_duplicate_skipped(self):
        self.assertIn("duplicate", self.dirty_reasons()[8])     # 2,1 after 1,2

    def test_self_link_skipped(self):
        self.assertIn("self-link", self.dirty_reasons()[9])     # 4,4

    def test_unknown_user_skipped(self):
        reason = self.dirty_reasons()[10]                       # 1,99
        self.assertIn("unknown", reason)
        self.assertIn("99", reason)

    def test_friendship_to_dropped_user_skipped(self):
        # User 6 had a blank name, so 6,1 points to a user that no longer exists.
        reason = self.dirty_reasons()[11]
        self.assertIn("unknown", reason)
        self.assertIn("6", reason)

    def test_non_integer_ids_skipped(self):
        users = {1: "A", 2: "B"}
        path = self.write_csv("id_a,id_b\n1,x\nfoo,2\n1,2\n")
        pairs, report = load_friendships(path, users)
        self.assertEqual(pairs, [(1, 2)])
        self.assertEqual([line for line, _ in report["skipped"]], [2, 3])
        for _, reason in report["skipped"]:
            self.assertIn("invalid id", reason)

    def test_wrong_number_of_columns_skipped(self):
        path = self.write_csv("id_a,id_b\n1\n1,2,3\n1,2\n")
        pairs, report = load_friendships(path, {1: "A", 2: "B"})
        self.assertEqual(pairs, [(1, 2)])
        self.assertEqual(len(report["skipped"]), 2)

    def test_keeps_first_order_of_pair(self):
        path = self.write_csv("id_a,id_b\n2,1\n1,2\n")
        pairs, report = load_friendships(path, {1: "A", 2: "B"})
        self.assertEqual(pairs, [(2, 1)])
        self.assertEqual(report["skipped"][0][0], 3)

    def test_empty_file_and_header_only(self):
        for text in ("", "id_a,id_b\n"):
            pairs, report = load_friendships(self.write_csv(text), CLEAN_USERS)
            self.assertEqual(pairs, [])
            self.assertEqual(report, {"loaded": 0, "skipped": []})

    def test_no_valid_users(self):
        pairs, report = load_friendships(os.path.join(DATA, "friendships.csv"), {})
        self.assertEqual(pairs, [])
        self.assertEqual(report["loaded"], 0)
        self.assertEqual(len(report["skipped"]), 5)


if __name__ == "__main__":
    unittest.main()
