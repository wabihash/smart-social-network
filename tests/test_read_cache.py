import os
import unittest
from unittest.mock import MagicMock, patch

from src import database


class TestReadCache(unittest.TestCase):
    def setUp(self):
        database.clear_cache()
        self.calls = 0

        @database._cached_read
        def read(user_id):
            self.calls += 1
            return {"id": user_id, "friends": [2, 3]}

        self.read = read

    def tearDown(self):
        database.clear_cache()

    def test_second_read_comes_from_memory(self):
        with patch.dict(os.environ, {"SSN_CACHE_SECONDS": "10"}):
            self.assertEqual(self.read(1), {"id": 1, "friends": [2, 3]})
            self.assertEqual(self.read(1), {"id": 1, "friends": [2, 3]})
            self.read(2)
        self.assertEqual(self.calls, 2)

    def test_changing_a_result_does_not_change_the_cache(self):
        with patch.dict(os.environ, {"SSN_CACHE_SECONDS": "10"}):
            self.read(1)["friends"].append(99)
            self.assertEqual(self.read(1)["friends"], [2, 3])

    def test_a_write_empties_the_cache(self):
        with patch.dict(os.environ, {"SSN_CACHE_SECONDS": "10"}), \
             patch("src.database._Session", MagicMock()), \
             patch("src.database._open_connection", MagicMock()):
            self.read(1)
            database._connect()          # what every write function does first
            self.read(1)
        self.assertEqual(self.calls, 2)

    def test_old_results_expire(self):
        with patch.dict(os.environ, {"SSN_CACHE_SECONDS": "10"}), patch("src.database.time.monotonic") as clock:
            clock.return_value = 100.0
            self.read(1)
            clock.return_value = 105.0
            self.read(1)
            clock.return_value = 111.0
            self.read(1)
        self.assertEqual(self.calls, 2)

    def test_zero_turns_the_cache_off(self):
        with patch.dict(os.environ, {"SSN_CACHE_SECONDS": "0"}):
            self.read(1)
            self.read(1)
        self.assertEqual(self.calls, 2)

    def test_real_read_functions_are_cached_and_writes_are_not(self):
        for name in ["load_network_from_database", "get_user", "get_photo", "list_friends", "users_with_photo",
                     "list_dismissed", "pending_request_targets", "list_friend_requests", "list_notifications"]:
            self.assertTrue(hasattr(getattr(database, name), "__wrapped__"), name)
        for name in ["create_account", "update_profile", "set_photo", "add_friendship", "remove_friendship",
                     "dismiss_user", "undo_dismiss", "create_friend_request", "answer_friend_request",
                     "mark_notifications_read", "get_login_row"]:
            self.assertFalse(hasattr(getattr(database, name), "__wrapped__"), name)


if __name__ == "__main__":
    unittest.main()
