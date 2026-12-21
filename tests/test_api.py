import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from src.api import app


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_home(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Smart Social Network API is running!"}
        )

    def test_health_check(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "healthy"})

    @patch("src.api.database.count_users", return_value=2)
    @patch(
        "src.api.database.list_users",
        return_value=[
            {"id": 1, "name": "Abel Tadesse"},
            {"id": 2, "name": "Ruth Kebede"}
        ]
    )
    def test_list_users(self, mock_list, mock_count):
        response = self.client.get("/users")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 2)
        self.assertEqual(len(response.json()["items"]), 2)

    @patch("src.api.database.get_user",
           return_value={"id": 1, "name": "Abel Tadesse"})
    def test_get_user(self, mock_get):
        response = self.client.get("/users/1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"id": 1, "name": "Abel Tadesse"}
        )

    @patch("src.api.database.get_user", return_value=None)
    def test_get_missing_user(self, mock_get):
        response = self.client.get("/users/999")

        self.assertEqual(response.status_code, 404)

    @patch("src.api.database.count_friends", return_value=1)
    @patch(
        "src.api.database.list_friends",
        return_value=[{"id": 2, "name": "Ruth Kebede"}]
    )
    @patch(
        "src.api.database.get_user",
        return_value={"id": 1, "name": "Abel Tadesse"}
    )
    def test_list_friends(self, mock_get, mock_list, mock_count):
        response = self.client.get("/users/1/friends")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        self.assertEqual(
            response.json()["items"],
            [{"id": 2, "name": "Ruth Kebede"}]
        )

    @patch("src.api.database.get_user", return_value=None)
    def test_friends_of_missing_user(self, mock_get):
        response = self.client.get("/users/999/friends")

        self.assertEqual(response.status_code, 404)

    @patch("src.api.database.count_users_by_prefix", return_value=1)
    @patch(
        "src.api.database.search_users_by_prefix",
        return_value=[{"id": 1, "name": "Abel Tadesse"}]
    )
    def test_search_users(self, mock_search, mock_count):
        response = self.client.get("/users/search?prefix=Ab")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        self.assertEqual(
            response.json()["items"],
            [{"id": 1, "name": "Abel Tadesse"}]
        )

    def test_search_requires_prefix(self):
        response = self.client.get("/users/search")

        self.assertEqual(response.status_code, 422)

    def test_invalid_user_id(self):
        response = self.client.get("/users/abc")

        self.assertEqual(response.status_code, 422)

    @patch("src.api.load_network")
    def test_cleaning_report_uses_row_id(self, mock_load):
        mock_load.return_value = (
            {1: "Abel Tadesse"},
            [(1, 2)],
            {"loaded": 1, "skipped": [(6, "blank name for id 6")]},
            {"loaded": 1, "skipped": [(7, "self-link 4,4")]},
        )
        response = self.client.get("/cleaning-report")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["users"]["loaded"], 1)
        self.assertEqual(
            body["users"]["skipped"],
            [{"row_id": 6, "reason": "blank name for id 6"}],
        )
        self.assertEqual(
            body["friendships"]["skipped"],
            [{"row_id": 7, "reason": "self-link 4,4"}],
        )
        self.assertIn("row_id", body["users"]["skipped"][0])


if __name__ == "__main__":
    unittest.main()