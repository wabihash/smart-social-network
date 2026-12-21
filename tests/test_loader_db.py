"""Tests for the database loaders in src/loader.py (owner: Rebira).

These run offline: an in-memory SQLite database with the same tables as Neon
(db/schema.sql and db/dirty_schema.sql) stands in for PostgreSQL. The loaders
only use plain SELECTs, so the same code runs on both.
"""

import csv
import os
import sqlite3
import unittest
from contextlib import contextmanager
from unittest.mock import patch

from src.bfs import bfs_depth2
from src.graph import Graph
from src.loader import (load_friendships, load_friendships_db, load_network,
                        load_users, load_users_db)
from src.merge_sort import merge_sort, top_n
from src.mutual import count_mutuals

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

CLEAN_USERS = {1: "Abel Tadesse", 2: "Ruth Kebede", 3: "Liya Daniel",
               4: "Selam Bekele", 5: "Dawit Alemu"}
CLEAN_PAIRS = [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]

SCHEMA = """
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE friendships (user_id_1 INTEGER NOT NULL, user_id_2 INTEGER NOT NULL,
                          PRIMARY KEY (user_id_1, user_id_2));
CREATE TABLE dirty_users (row_id INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT, name TEXT);
CREATE TABLE dirty_friendships (row_id INTEGER PRIMARY KEY AUTOINCREMENT, id_a TEXT, id_b TEXT);
"""


def _csv_rows(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.reader(f))[1:]          # drop the header


class DBTestCase(unittest.TestCase):
    """Gives every test a fresh in-memory database with empty tables."""

    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.executescript(SCHEMA)

    def tearDown(self):
        self.conn.close()

    def add_users(self, rows, table="dirty_users"):
        self.conn.executemany(f"INSERT INTO {table} (id, name) VALUES (?, ?)", rows)

    def add_pairs(self, rows, table="dirty_friendships"):
        self.conn.executemany(f"INSERT INTO {table} (id_a, id_b) VALUES (?, ?)", rows)

    def fill_clean(self):
        self.conn.executemany("INSERT INTO users VALUES (?, ?)", CLEAN_USERS.items())
        self.conn.executemany("INSERT INTO friendships VALUES (?, ?)", CLEAN_PAIRS)

    def fill_dirty_from_csv(self):
        self.add_users(_csv_rows("dirty_users.csv"))
        self.add_pairs(_csv_rows("dirty_friendships.csv"))


class TestCleanTables(DBTestCase):
    def test_load_clean_users(self):
        self.fill_clean()
        users, report = load_users_db(self.conn)
        self.assertEqual(users, CLEAN_USERS)
        self.assertEqual(report, {"loaded": 5, "skipped": []})

    def test_load_clean_friendships(self):
        self.fill_clean()
        friendships, report = load_friendships_db(CLEAN_USERS, self.conn)
        self.assertEqual(sorted(friendships), sorted(CLEAN_PAIRS))
        self.assertEqual(report, {"loaded": 5, "skipped": []})

    def test_empty_tables(self):
        users, ureport = load_users_db(self.conn)
        pairs, freport = load_friendships_db(users, self.conn)
        self.assertEqual((users, pairs), ({}, []))
        self.assertEqual(ureport, {"loaded": 0, "skipped": []})
        self.assertEqual(freport, {"loaded": 0, "skipped": []})


class TestDirtyUsers(DBTestCase):
    def test_dirty_users_from_the_demo_data(self):
        self.fill_dirty_from_csv()
        users, report = load_users_db(self.conn, dirty=True)
        self.assertEqual(users, CLEAN_USERS)
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(report["skipped"], [(6, "blank name for id 6")])

    def test_blank_and_whitespace_and_null_names(self):
        self.add_users([("1", ""), ("2", "   "), ("3", None), ("4", "Ok")])
        users, report = load_users_db(self.conn, dirty=True)
        self.assertEqual(users, {4: "Ok"})
        self.assertEqual([r for r, _ in report["skipped"]], [1, 2, 3])
        self.assertTrue(all("blank name" in why for _, why in report["skipped"]))

    def test_invalid_ids_text_and_null(self):
        self.add_users([("abc", "A"), (None, "B"), ("1.5", "C"), ("", "D"), ("7", "Good")])
        users, report = load_users_db(self.conn, dirty=True)
        self.assertEqual(users, {7: "Good"})
        self.assertEqual([r for r, _ in report["skipped"]], [1, 2, 3, 4])
        self.assertTrue(all("invalid id" in why for _, why in report["skipped"]))

    def test_duplicate_id_keeps_first(self):
        self.add_users([("1", "First"), ("1", "Second"), (" 1 ", "Third")])
        users, report = load_users_db(self.conn, dirty=True)
        self.assertEqual(users, {1: "First"})
        self.assertEqual(report["skipped"], [(2, "duplicate user id 1"), (3, "duplicate user id 1")])

    def test_names_and_ids_are_stripped(self):
        self.add_users([(" 3 ", "  Liya  ")])
        users, _ = load_users_db(self.conn, dirty=True)
        self.assertEqual(users, {3: "Liya"})

    def test_row_ids_follow_insertion_order(self):
        self.add_users([("1", "A"), ("2", ""), ("3", "C"), ("4", "")])
        _, report = load_users_db(self.conn, dirty=True)
        self.assertEqual([r for r, _ in report["skipped"]], [2, 4])


class TestDirtyFriendships(DBTestCase):
    def test_dirty_friendships_from_the_demo_data(self):
        self.fill_dirty_from_csv()
        users, _ = load_users_db(self.conn, dirty=True)
        friendships, report = load_friendships_db(users, self.conn, dirty=True)
        self.assertEqual(sorted(friendships), sorted(CLEAN_PAIRS))
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(report["skipped"], [
            (6, "duplicate friendship 1,2"),
            (7, "duplicate friendship 2,1"),        # reversed duplicate
            (8, "self-link 4,4"),
            (9, "unknown user id 99"),
            (10, "unknown user id 6"),              # 6 was dropped: blank name
        ])

    def test_invalid_and_null_ids(self):
        self.add_pairs([("1", "x"), (None, "2"), ("1", "2")])
        friendships, report = load_friendships_db({1: "A", 2: "B"}, self.conn, dirty=True)
        self.assertEqual(friendships, [(1, 2)])
        self.assertEqual([r for r, _ in report["skipped"]], [1, 2])
        self.assertTrue(all("invalid id" in why for _, why in report["skipped"]))

    def test_reversed_pair_is_a_duplicate_either_way(self):
        self.add_pairs([("2", "1"), ("1", "2")])
        friendships, report = load_friendships_db({1: "A", 2: "B"}, self.conn, dirty=True)
        self.assertEqual(friendships, [(2, 1)])
        self.assertEqual(report["skipped"], [(2, "duplicate friendship 1,2")])

    def test_friendship_to_a_missing_user_is_skipped(self):
        self.add_pairs([("1", "2")])
        friendships, report = load_friendships_db({1: "A"}, self.conn, dirty=True)
        self.assertEqual(friendships, [])
        self.assertEqual(report["skipped"], [(1, "unknown user id 2")])


class TestSameAsCSV(DBTestCase):
    """The database loader must agree with the CSV loader on the same data."""

    def test_dirty_table_gives_the_same_data_and_reasons_as_the_dirty_csv(self):
        self.fill_dirty_from_csv()
        db_users, db_ureport = load_users_db(self.conn, dirty=True)
        db_pairs, db_freport = load_friendships_db(db_users, self.conn, dirty=True)

        csv_users, csv_ureport = load_users(os.path.join(DATA, "dirty_users.csv"))
        csv_pairs, csv_freport = load_friendships(os.path.join(DATA, "dirty_friendships.csv"), csv_users)

        self.assertEqual(db_users, csv_users)
        self.assertEqual(db_pairs, csv_pairs)
        # Same reasons in the same order; only the row number differs
        # (line number in a file = row_id + 1 because of the header line).
        self.assertEqual([why for _, why in db_ureport["skipped"]],
                         [why for _, why in csv_ureport["skipped"]])
        self.assertEqual([why for _, why in db_freport["skipped"]],
                         [why for _, why in csv_freport["skipped"]])
        self.assertEqual([r + 1 for r, _ in db_freport["skipped"]],
                         [r for r, _ in csv_freport["skipped"]])

    def test_dirty_and_clean_tables_give_the_same_network(self):
        self.fill_clean()
        self.fill_dirty_from_csv()
        clean = load_network(self.conn)
        dirty = load_network(self.conn, dirty=True)
        self.assertEqual(clean[0], dirty[0])
        self.assertEqual(sorted(clean[1]), sorted(dirty[1]))


class TestLoadNetworkEndToEnd(DBTestCase):
    """Database rows -> loader -> the existing algorithm modules."""

    def recommend(self, users, friendships, user_id):
        graph = Graph()
        for uid, name in users.items():
            graph.add_user(uid, name)
        for a, b in friendships:
            graph.add_friendship(a, b)
        _friends, candidates = bfs_depth2(graph, user_id)
        mutuals = count_mutuals(graph, user_id, candidates)
        items = [(cid, graph.name_of(cid), len(shared)) for cid, shared in mutuals.items()]
        return [(name, count) for _cid, name, count in top_n(merge_sort(items, key=lambda t: t[2]), 5)]

    def test_clean_tables_recommend_selam_then_dawit_for_abel(self):
        self.fill_clean()
        users, friendships, _, _ = load_network(self.conn)
        self.assertEqual(self.recommend(users, friendships, 1),
                         [("Selam Bekele", 2), ("Dawit Alemu", 1)])

    def test_dirty_tables_give_the_same_recommendations(self):
        self.fill_dirty_from_csv()
        users, friendships, ureport, freport = load_network(self.conn, dirty=True)
        self.assertEqual(self.recommend(users, friendships, 1),
                         [("Selam Bekele", 2), ("Dawit Alemu", 1)])
        self.assertEqual(len(ureport["skipped"]) + len(freport["skipped"]), 6)


class TestConnectionHandling(unittest.TestCase):
    def test_without_a_connection_it_borrows_the_shared_database_connection(self):
        conn = sqlite3.connect(":memory:")
        conn.executescript(SCHEMA)
        conn.executemany("INSERT INTO users VALUES (?, ?)", CLEAN_USERS.items())
        opened = []

        @contextmanager
        def fake_connect():
            opened.append(True)
            yield conn

        with patch("src.database._connect", fake_connect):
            users, report = load_users_db()
        self.assertEqual(users, CLEAN_USERS)
        self.assertEqual(report["loaded"], 5)
        self.assertEqual(opened, [True])
        conn.close()

    def test_a_given_connection_is_used_and_left_open(self):
        conn = sqlite3.connect(":memory:")
        conn.executescript(SCHEMA)
        load_users_db(conn)
        conn.execute("SELECT 1")        # would raise if the loader had closed it
        conn.close()


if __name__ == "__main__":
    unittest.main()
