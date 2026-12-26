import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from src.api import app
from src.password_utils import hash_password


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    @patch("src.api.database.users_with_photo", return_value={5})
    @patch("src.api.database.pending_request_targets", return_value={5})
    @patch("src.api.database.list_dismissed", return_value=[])
    @patch("src.api.load_database_structures")
    def test_suggestions_from_algorithm(self, load, dismissed, pending, photos):
        from src.graph import Graph
        graph=Graph()
        users={i:str(i) for i in range(1,6)}
        for i,n in users.items(): graph.add_user(i,n)
        graph.add_friendship(1,2); graph.add_friendship(2,4); graph.add_friendship(1,3); graph.add_friendship(3,5)
        load.return_value=(users,graph,None)
        r=self.client.get('/users/1/suggestions')
        self.assertEqual([x['id'] for x in r.json()['items']],[4,5])
        self.assertTrue(r.json()['items'][1]['requested'])

    @patch("src.api.database.get_user", return_value={"id":1})
    @patch("src.api.database.dismiss_user", return_value=True)
    def test_dismiss_and_conflict(self, dismiss, get):
        self.assertEqual(self.client.post('/dismissed',json={"user_id":1,"dismissed_id":2}).status_code,201)
        dismiss.return_value=False
        self.assertEqual(self.client.post('/dismissed',json={"user_id":1,"dismissed_id":2}).status_code,409)

    @patch("src.api.database.undo_dismiss", return_value=True)
    def test_undo_dismiss(self, undo):
        self.assertEqual(self.client.delete('/dismissed/1/2').status_code,204)

    @patch("src.api.database.are_friends", return_value=False)
    @patch("src.api.database.create_friend_request", return_value=8)
    @patch("src.api.database.get_user", return_value={"id":1})
    def test_send_request(self, get, create, friends):
        self.assertEqual(self.client.post('/friend-requests',json={"from_id":1,"to_id":2}).json(),{"id":8,"status":"pending"})

    @patch("src.api.database.users_with_photo", return_value=set())
    @patch("src.api.database.list_friend_requests", return_value=([(7,2,'Two','old')],[]))
    @patch("src.api.load_database_structures")
    def test_requests_queued_oldest_first(self, load, rows, photos):
        from src.graph import Graph
        graph=Graph(); graph.add_user(1,'One'); graph.add_user(2,'Two')
        load.return_value=({1:'One',2:'Two'},graph,None)
        r=self.client.get('/users/1/friend-requests')
        self.assertEqual(r.json()['received'][0]['id'],7)

    @patch("src.api.notify_suggestion_changes")
    @patch("src.api.database.answer_friend_request", return_value={"sender":6,"receiver":1,"status":"accepted"})
    @patch("src.api.load_database_structures")
    def test_answer_accepted_triggers_suggestions(self, load, answer, notify):
        from src.graph import Graph
        graph=Graph(); graph.add_user(1,"Abel"); graph.add_user(6,"Abenet")
        load.return_value=({1:"Abel",6:"Abenet"},graph,None)
        r=self.client.put('/friend-requests/10',json={"status":"accepted"})
        self.assertEqual(r.json(),{"id":10,"status":"accepted"}); notify.assert_called_once()

    @patch("src.api.database.list_notifications", return_value=[(2,"Second",False,"later",1,"A",True),(1,"First",True,"earlier",None,None,False)])
    @patch("src.api.database.get_user", return_value={"id":1})
    def test_notifications_include_actor_and_unread(self, user, rows):
        r=self.client.get('/users/1/notifications').json()
        self.assertEqual(r['items'][0]['actor'],{"id":1,"name":"A","has_photo":True}); self.assertEqual(r['unread'],1)

    @patch("src.api.database.mark_notifications_read", return_value=3)
    @patch("src.api.database.get_user", return_value={"id":1})
    def test_read_all_notifications(self, user, mark):
        self.assertEqual(self.client.put('/users/1/notifications/read-all').json(),{"updated":3})

    def test_suggestion_notification_seed_graph_exact_messages(self):
        from src.graph import Graph
        from src.api import notify_suggestion_changes
        names={1:"Abel Tadesse",2:"Ruth Kebede",3:"Liya Daniel",4:"Selam Bekele",5:"Dawit Alemu",6:"Abenet Kassa",7:"Abigail Mekonnen",8:"Abraham Desta"}
        before=Graph()
        for uid,name in names.items(): before.add_user(uid,name)
        for a,b in [(1,2),(1,3),(2,4),(3,4),(2,5)]: before.add_friendship(a,b)
        after=__import__('src.api',fromlist=['_copy_graph'])._copy_graph(before); after.add_friendship(1,6)
        with patch('src.api.database.list_dismissed',return_value=[]), patch('src.api.database.insert_notifications') as insert:
            notify_suggestion_changes(before,after,1,6)
        rows=insert.call_args.args[0]
        expected={(2,"New suggestion: Abenet Kassa, 1 mutual friend.",6),(3,"New suggestion: Abenet Kassa, 1 mutual friend.",6),(6,"New suggestion: Liya Daniel, 1 mutual friend.",3),(6,"New suggestion: Ruth Kebede, 1 mutual friend.",2)}
        self.assertEqual(set(rows),expected)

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

    @patch("src.api.database.create_account", return_value={"id": 4, "name": "Test Person", "email": "test@gmail.com", "bio": None, "has_photo": False})
    def test_signup(self, create):
        r = self.client.post("/auth/signup", json={"name":" Test Person ","email":"TEST@gmail.com","password":"Correct-pass1"})
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password_hash", r.json())

    @patch("src.api.database.create_account", side_effect=__import__("src.database", fromlist=["EmailTakenError"]).EmailTakenError())
    def test_signup_duplicate(self, create):
        self.assertEqual(self.client.post("/auth/signup", json={"name":"A","email":"a@gmail.com","password":"12345678"}).status_code, 409)

    def test_signup_rejects_bad_input(self):
        for body in ({"name":" ","email":"a@gmail.com","password":"12345678"}, {"name":"A","email":"bad","password":"12345678"}, {"name":"A","email":"a@gmail.com","password":"short"}):
            self.assertEqual(self.client.post("/auth/signup", json=body).status_code, 400)

    @patch("src.api.database.create_account")
    def test_signup_accepts_only_gmail(self, create):
        for email in ("a@example.com", "a@yahoo.com", "a@gmail.co", "a@gmail.com.et", "a@notgmail.com", "a@mail.gmail.com", "@gmail.com", "a@b@gmail.com", "a b@gmail.com"):
            r = self.client.post("/auth/signup", json={"name":"A","email":email,"password":"12345678"})
            self.assertEqual((email, r.status_code), (email, 400))
            self.assertIn("Gmail", r.json()["detail"])
        create.assert_not_called()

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
        self.assertEqual(self.client.put("/users/1", json={"name":"A","email":"used@gmail.com"}).status_code, 409)

    @patch("src.api.database.update_profile", return_value=True)
    @patch("src.api.database.get_user", return_value={"id":1,"name":"A","email":"abel@example.com","bio":None,"has_photo":False})
    def test_profile_email_change_must_be_gmail(self, get, update):
        for email in ("new@example.com", "a@yahoo.com", "bad", ""):
            r = self.client.put("/users/1", json={"name":"A","email":email})
            self.assertEqual((email, r.status_code), (email, 400))
        update.assert_not_called()
        for email in ("ABEL@example.com", "abel@gmail.com"):
            self.assertEqual(self.client.put("/users/1", json={"name":"A","email":email}).status_code, 200)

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

    @patch("src.api.database.users_with_photo", return_value=set())
    @patch("src.api.load_database_structures")
    @patch("src.api.database.count_friends", return_value=1)
    @patch(
        "src.api.database.list_friends",
        return_value=[{"id": 2, "name": "Ruth Kebede"}]
    )
    @patch(
        "src.api.database.get_user",
        return_value={"id": 1, "name": "Abel Tadesse"}
    )
    def test_list_friends(self, mock_get, mock_list, mock_count, mock_load, mock_photos):
        from src.graph import Graph
        graph=Graph(); graph.add_user(1,"Abel Tadesse"); graph.add_user(2,"Ruth Kebede")
        mock_load.return_value=({1:"Abel Tadesse",2:"Ruth Kebede"},graph,None)
        response = self.client.get("/users/1/friends")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        self.assertEqual(
            response.json()["items"],
            [{"id": 2, "name": "Ruth Kebede", "has_photo": False, "mutual": 0}]
        )

    @patch("src.api.database.get_user", return_value=None)
    def test_friends_of_missing_user(self, mock_get):
        response = self.client.get("/users/999/friends")

        self.assertEqual(response.status_code, 404)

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
