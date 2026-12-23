"""Offline unit tests for the Neon persistence adapter's validation and paging."""

import unittest
from unittest.mock import patch

from src import database


class _FakeCursor:
    def __init__(self, rows=None):
        self.rows = list(rows or [])
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))

    def fetchall(self):
        return self.rows


class _FakeConnection:
    def __init__(self, cursor):
        self._cursor = cursor

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def cursor(self):
        return self._cursor


class TestDatabaseValidation(unittest.TestCase):
    def test_check_id_accepts_postgres_integer(self):
        self.assertEqual(database._check_id(12), 12)
        self.assertEqual(database._check_id(database.INT_MIN), database.INT_MIN)
        self.assertEqual(database._check_id(database.INT_MAX), database.INT_MAX)

    def test_check_id_rejects_non_integer_and_out_of_range(self):
        for value in (True, 1.5, "12", database.INT_MAX + 1, database.INT_MIN - 1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    database._check_id(value)

    def test_clean_name_trims_whitespace(self):
        self.assertEqual(database._clean_name("  Ada Lovelace  "), "Ada Lovelace")

    def test_clean_name_rejects_invalid_values(self):
        for value in (None, "   ", "bad\x00name", "x" * (database.MAX_NAME_LENGTH + 1)):
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError):
                    database._clean_name(value)

    def test_check_paging_rejects_invalid_ranges(self):
        for limit, offset in ((0, 0), (-1, 0), (10, -1)):
            with self.subTest(limit=limit, offset=offset):
                with self.assertRaises(ValueError):
                    database._check_paging(limit, offset)

    def test_like_prefix_escapes_wildcards(self):
        self.assertEqual(database._like_prefix(r"a%_b\\c"), r"a\%\_b\\\\c%")


class TestDatabasePagingQueries(unittest.TestCase):
    def test_get_user_selects_profile_without_sensitive_columns(self):
        cursor = _FakeCursor()
        cursor.fetchone = unittest.mock.Mock(return_value=(2, "A", "a@b", "bio", True))
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            user = database.get_user(2)
        self.assertEqual(user, {"id": 2, "name": "A", "email": "a@b", "bio": "bio", "has_photo": True})
        self.assertNotIn("password_hash", cursor.calls[0][0])
        self.assertNotIn("photo,", cursor.calls[0][0])

    def test_create_account_returns_public_shape_and_parameterizes_values(self):
        cursor = _FakeCursor()
        cursor.fetchone = unittest.mock.Mock(return_value=(5, "A", "a@b"))
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            user = database.create_account(" A ", "A@B", "hash")
        self.assertEqual(user, {"id": 5, "name": "A", "email": "a@b", "bio": None, "has_photo": False})
        self.assertEqual(cursor.calls[0][1], ("A", "a@b", "hash"))

    def test_update_profile_can_clear_bio(self):
        cursor = _FakeCursor()
        cursor.rowcount = 1
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            self.assertTrue(database.update_profile(2, "A", "   ", None, bio_provided=True))
        self.assertIn("CASE WHEN %s THEN %s ELSE bio END", cursor.calls[0][0])
        self.assertEqual(cursor.calls[0][1], ("A", True, None, None, 2))

    def test_update_profile_preserves_omitted_bio(self):
        cursor = _FakeCursor()
        cursor.rowcount = 1
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            database.update_profile(2, "A", None, None, bio_provided=False)
        self.assertEqual(cursor.calls[0][1], ("A", False, None, None, 2))

    def test_list_friendships_uses_limit_and_offset(self):
        cursor = _FakeCursor([(1, 2), (1, 3)])
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            rows = database.list_friendships(limit=25, offset=50)
        self.assertEqual(rows, [(1, 2), (1, 3)])
        sql, params = cursor.calls[0]
        self.assertIn("LIMIT %s OFFSET %s", sql)
        self.assertEqual(params, (25, 50))

    def test_list_friendships_rejects_invalid_page(self):
        with self.assertRaises(ValueError):
            database.list_friendships(limit=0, offset=0)

    def test_two_hop_loader_reads_edges_and_only_their_users(self):
        cursor = _FakeCursor([(1, 2), (2, 3)])
        # Return edge rows for the first fetchall and user rows for the second.
        cursor.fetchall = unittest.mock.Mock(side_effect=[[(1, 2), (2, 3)],
                                                          [(1, "A"), (2, "B"), (3, "C")]])
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            users, edges = database.load_two_hop_network(1)
        self.assertEqual(users, {1: "A", 2: "B", 3: "C"})
        self.assertEqual(edges, [(1, 2), (2, 3)])
        self.assertIn("REPEATABLE READ READ ONLY", cursor.calls[0][0])
        self.assertIn("ANY(%s)", cursor.calls[2][0])


class TestDismissCancelsRequest(unittest.TestCase):
    def dismiss(self, cancelled):
        cursor = _FakeCursor()
        cursor.fetchone = lambda: (1,)
        cursor.rowcount = cancelled
        with patch("src.database._connect", return_value=_FakeConnection(cursor)):
            self.assertTrue(database.dismiss_user(1, 4))
        return cursor.calls

    def test_cancels_only_my_pending_request_and_its_notification(self):
        calls = self.dismiss(cancelled=1)
        self.assertEqual(len(calls), 3)
        self.assertIn("DELETE FROM public.friend_requests", calls[1][0])
        self.assertIn("status='pending'", calls[1][0])
        self.assertEqual(calls[1][1], (1, 4))      # from me, to them
        self.assertIn("DELETE FROM public.notifications", calls[2][0])
        self.assertEqual(calls[2][1], (4, 1))      # their notification about me

    def test_leaves_notifications_alone_when_no_request_was_pending(self):
        self.assertEqual(len(self.dismiss(cancelled=0)), 2)


if __name__ == "__main__":
    unittest.main()
