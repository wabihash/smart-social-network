import os
import threading
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import api


class TestKeepNeonAwake(unittest.TestCase):
    def test_pings_at_once_and_stops_when_asked(self):
        stop = threading.Event()
        calls = []

        def ping():
            calls.append(1)
            stop.set()            # stop after the first ping

        with patch("src.api.database.count_users", side_effect=ping):
            api._keep_neon_awake(stop)
        self.assertEqual(calls, [1])

    def test_a_failed_ping_does_not_crash(self):
        stop = threading.Event()

        def boom():
            stop.set()
            raise RuntimeError("Neon is waking up")

        with patch("src.api.database.count_users", side_effect=boom):
            api._keep_neon_awake(stop)   # returns without raising

    def test_startup_warms_the_database(self):
        pinged = threading.Event()
        with patch.dict(os.environ, {"SSN_KEEP_AWAKE_SECONDS": "60"}), \
             patch("src.api.database.count_users", side_effect=lambda: pinged.set()):
            with TestClient(api.app):
                self.assertTrue(pinged.wait(5))

    def test_zero_turns_it_off(self):
        with patch.dict(os.environ, {"SSN_KEEP_AWAKE_SECONDS": "0"}), \
             patch("src.api.database.count_users") as ping:
            with TestClient(api.app):
                pass
        ping.assert_not_called()


if __name__ == "__main__":
    unittest.main()
