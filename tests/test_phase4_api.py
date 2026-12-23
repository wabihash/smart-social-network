"""Phase 4 endpoints: search (Trie), why suggested (BFS), network (Graph), cleaning report summary."""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api import app
from src.main import build_graph, build_trie

SEED_USERS = {
    1: "Abel Tadesse", 2: "Ruth Kebede", 3: "Liya Daniel", 4: "Selam Bekele",
    5: "Dawit Alemu", 6: "Abenet Kassa", 7: "Abigail Mekonnen", 8: "Abraham Desta",
}
SEED_FRIENDSHIPS = [(1, 2), (1, 3), (2, 4), (3, 4), (2, 5)]


def seed_structures():
    return SEED_USERS, build_graph(SEED_USERS, SEED_FRIENDSHIPS), build_trie(SEED_USERS)


@patch("src.api.database.users_with_photo", return_value={6})
@patch("src.api.load_database_structures", side_effect=lambda: seed_structures())
class TestSearchFromTrie(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_ab_finds_four_names_in_alphabetical_order(self, _load, _photos):
        body = self.client.get("/users/search?prefix=Ab&user_id=1").json()
        self.assertEqual(body["total"], 4)
        self.assertEqual([item["name"] for item in body["items"]],
                         ["Abel Tadesse", "Abenet Kassa", "Abigail Mekonnen", "Abraham Desta"])

    def test_relation_mutual_and_photo(self, _load, _photos):
        items = {i["id"]: i for i in self.client.get("/users/search?prefix=a&user_id=1").json()["items"]}
        self.assertEqual(items[1]["relation"], "you")
        self.assertEqual(items[6]["relation"], "none")
        self.assertTrue(items[6]["has_photo"])
        ruth = self.client.get("/users/search?prefix=Ru&user_id=1").json()["items"][0]
        self.assertEqual((ruth["relation"], ruth["mutual"]), ("friend", 0))
        selam = self.client.get("/users/search?prefix=sel&user_id=1").json()["items"][0]
        self.assertEqual((selam["relation"], selam["mutual"]), ("none", 2))

    def test_case_insensitive_and_paging(self, _load, _photos):
        body = self.client.get("/users/search?prefix=aB&limit=2&offset=1").json()
        self.assertEqual(body["total"], 4)
        self.assertEqual([i["id"] for i in body["items"]], [6, 7])

    def test_no_match(self, _load, _photos):
        body = self.client.get("/users/search?prefix=zz").json()
        self.assertEqual((body["items"], body["total"]), ([], 0))

    def test_prefix_required(self, _load, _photos):
        self.assertEqual(self.client.get("/users/search").status_code, 422)


@patch("src.api.database.pending_request_targets", return_value={4})
@patch("src.api.database.users_with_photo", return_value=set())
@patch("src.api.load_database_structures", side_effect=lambda: seed_structures())
class TestWhySuggested(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_selam_path_and_shared_friends(self, *_):
        body = self.client.get("/why-suggested?user_id=1&candidate_id=4").json()
        self.assertEqual(body["mutual"], 2)
        self.assertEqual([f["name"] for f in body["shared_friends"]], ["Liya Daniel", "Ruth Kebede"])
        self.assertEqual(body["path"], [1, 3, 4])
        self.assertEqual(body["path_names"], ["Abel Tadesse", "Liya Daniel", "Selam Bekele"])
        self.assertTrue(body["requested"])

    def test_dawit_one_mutual(self, *_):
        body = self.client.get("/why-suggested?user_id=1&candidate_id=5").json()
        self.assertEqual((body["mutual"], body["path"]), (1, [1, 2, 5]))
        self.assertFalse(body["requested"])

    def test_friend_is_rejected(self, *_):
        self.assertEqual(self.client.get("/why-suggested?user_id=1&candidate_id=2").status_code, 400)

    def test_not_two_steps_away_is_rejected(self, *_):
        self.assertEqual(self.client.get("/why-suggested?user_id=1&candidate_id=6").status_code, 400)

    def test_unknown_user(self, *_):
        self.assertEqual(self.client.get("/why-suggested?user_id=1&candidate_id=99").status_code, 404)


@patch("src.api.database.users_with_photo", return_value=set())
@patch("src.api.load_database_structures", side_effect=lambda: seed_structures())
class TestNetworkFromGraph(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_abel_network(self, *_):
        body = self.client.get("/users/1/network").json()
        self.assertEqual(body["friends"], [2, 3])
        self.assertEqual(body["candidates"], [4, 5])
        self.assertEqual([n["id"] for n in body["nodes"]], [1, 2, 3, 4, 5])
        self.assertEqual(body["edges"], [{"a": 1, "b": 2}, {"a": 1, "b": 3}, {"a": 2, "b": 4},
                                         {"a": 2, "b": 5}, {"a": 3, "b": 4}])

    def test_user_without_friends(self, *_):
        body = self.client.get("/users/8/network").json()
        self.assertEqual((body["friends"], body["candidates"], body["edges"]), ([], [], []))

    def test_unknown_user(self, *_):
        self.assertEqual(self.client.get("/users/99/network").status_code, 404)


class TestCleaningReportSummary(unittest.TestCase):
    @patch("src.api.load_network")
    def test_summary_counts_reasons(self, load):
        load.return_value = (
            {}, [],
            {"loaded": 5, "skipped": [(6, "blank name for id 6")]},
            {"loaded": 5, "skipped": [(6, "duplicate friendship 1,2"), (7, "duplicate friendship 2,1"),
                                      (8, "self-link 4,4"), (9, "unknown user id 99"),
                                      (10, "unknown user id 6")]},
        )
        summary = TestClient(app).get("/cleaning-report").json()["summary"]
        self.assertEqual(summary, {
            "user_rows": 6, "users_loaded": 5, "friendship_rows": 10, "friendships_loaded": 5,
            "duplicate_friendships": 2, "self_links": 1, "unknown_ids": 2, "blank_names": 1,
        })


if __name__ == "__main__":
    unittest.main()


class TestBenchmarkEndpoint(unittest.TestCase):
    def test_benchmark_returns_a_time_per_operation_and_size(self):
        from fastapi.testclient import TestClient
        from src.api import app
        response = TestClient(app).get("/benchmark?sizes=100,50")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["sizes"], [50, 100])
        names = [op["name"] for op in body["operations"]]
        self.assertIn("recommend (full)", names)
        for op in body["operations"]:
            self.assertEqual(len(op["times_ms"]), 2)
            self.assertTrue(all(t >= 0 for t in op["times_ms"]))
            self.assertTrue(op["big_o"].startswith("O("), op["name"])

    def test_friends_benchmark_returns_the_second_test(self):
        from fastapi.testclient import TestClient
        from src.api import app
        with patch("src.api.bench_all.run_friends", return_value={"friends": [10, 50, 100]}) as run:
            response = TestClient(app).get("/benchmark/friends")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"friends": [10, 50, 100]})
        run.assert_called_once_with()

    def test_benchmark_rejects_bad_sizes(self):
        from fastapi.testclient import TestClient
        from src.api import app
        client = TestClient(app)
        for sizes in ["abc", "5", "100000", "1,2,3,4,5,6"]:
            self.assertEqual(client.get(f"/benchmark?sizes={sizes}").status_code, 400, sizes)
