import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from src.api import app
from src.password_utils import hash_password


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

    @patch("src.api.database.create_account", return_value={"id": 4, "name": "Test Person", "email": "test@example.com", "bio": None, "has_photo": False})
    def test_signup(self, create):
        r = self.client.post("/auth/signup", json={"name":" Test Person ","email":"TEST@example.com","password":"Correct-pass1"})
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password_hash", r.json())

    @patch("src.api.database.create_account", side_effect=__import__("src.database", fromlist=["EmailTakenError"]).EmailTakenError())
    def test_signup_duplicate(self, create):
        self.assertEqual(self.client.post("/auth/signup", json={"name":"A","email":"a@b","password":"12345678"}).status_code, 409)

    def test_signup_rejects_bad_input(self):
        for body in ({"name":" ","email":"a@b","password":"12345678"}, {"name":"A","email":"bad","password":"12345678"}, {"name":"A","email":"a@b","password":"short"}):
            self.assertEqual(self.client.post("/auth/signup", json=body).status_code, 400)

    @patch("src.api.database.get_login_row", return_value={"id":1,"name":"Abel","email":"abel@example.com","bio":None,"has_photo":False,"password_hash":hash_password("Correct-pass1")})
    def test_login(self, row):
        self.assertEqual(self.client.post("/auth/login", json={"email":"abel@example.com","password":"Correct-pass1"}).status_code, 200)

    @patch("src.api.database.get_login_row", return_value=None)
    def test_login_failures_same_detail(self, row):
        unknown = self.client.post("/auth/login", json={"email":"no@example.com","password":"wrong"}).json()
        with patch("src.api.database.get_login_row", return_value={"id":1,"password_hash":hash_password("Correct-pass1")}):
            wrong = self.client.post("/auth/login", json={"email":"a@b","password":"wrong"}).json()
        self.assertEqual(unknown["detail"], wrong["detail"])

    @patch("src.api.database.update_profile", return_value=True)
    @patch("src.api.database.get_user", return_value={"id":1,"name":"A","email":"a@b","bio":None,"has_photo":False})
    def test_put_profile_json(self, get, update):
        self.assertEqual(self.client.put("/users/1", json={"name":"A"}).status_code, 200)

    @patch("src.api.database.get_photo", return_value=(b"\x89PNG\r\n\x1a\nabc", "image/png"))
    def test_get_photo(self, photo):
        r = self.client.get("/users/1/photo")
        self.assertEqual(r.content, b"\x89PNG\r\n\x1a\nabc")
        self.assertEqual(r.headers["content-type"], "image/png")

    @patch("src.api.database.set_photo", return_value=True)
    def test_photo_upload_and_validation(self, save):
        raw = b"\x89PNG\r\n\x1a\nabc"
        import base64
        valid = "data:image/png;base64," + base64.b64encode(raw).decode()
        self.assertEqual(self.client.put("/users/1/photo", json={"photo": valid}).status_code, 200)
        invalid = "data:image/png;base64," + base64.b64encode(b"plain text").decode()
        self.assertEqual(self.client.put("/users/1/photo", json={"photo": invalid}).status_code, 400)
        oversized = "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"x" * 300000).decode()
        self.assertEqual(self.client.put("/users/1/photo", json={"photo": oversized}).status_code, 400)

    @patch("src.api.database.clear_photo", return_value=True)
    def test_delete_photo(self, clear):
        self.assertEqual(self.client.delete("/users/1/photo").status_code, 204)

    @patch("src.api.database.get_photo", return_value=None)
    def test_missing_photo(self, photo):
        self.assertEqual(self.client.get("/users/1/photo").status_code, 404)

    @patch("src.api.database.update_profile", side_effect=__import__("src.database", fromlist=["EmailTakenError"]).EmailTakenError())
    def test_profile_duplicate_email(self, update):
        self.assertEqual(self.client.put("/users/1", json={"name":"A","email":"used@example.com"}).status_code, 409)

    @patch("src.api.database.update_profile", return_value=False)
    def test_profile_unknown_user(self, update):
        self.assertEqual(self.client.put("/users/999", json={"name":"A"}).status_code, 404)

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
           return_value={"id": 1, "name": "Abel Tadesse", "email": "abel@example.com", "bio": None, "has_photo": False})
    def test_get_user(self, mock_get):
        response = self.client.get("/users/1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"id": 1, "name": "Abel Tadesse", "email": "abel@example.com", "bio": None, "has_photo": False}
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
