import json
import shutil
import unittest
from pathlib import Path

from app import app as production_app
from backend import create_app


class UserApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.test_root = Path("tests/.tmp") / self._testMethodName
        self.test_root.mkdir(parents=True, exist_ok=True)
        self.data_file = self.test_root / "users.json"
        self.data_file.write_text("[]", encoding="utf-8")

        self.app = create_app(user_data_file=str(self.data_file))
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_health_endpoint(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_create_and_get_user(self) -> None:
        create_response = self.client.post(
            "/users",
            json={"name": "Alice Johnson", "email": "Alice@Example.com"},
        )

        self.assertEqual(create_response.status_code, 201)
        created_user = create_response.get_json()
        self.assertEqual(created_user["name"], "Alice Johnson")
        self.assertEqual(created_user["email"], "alice@example.com")

        get_response = self.client.get(f"/users/{created_user['id']}")
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.get_json()["id"], created_user["id"])

    def test_list_users_supports_search_and_sort(self) -> None:
        self.client.post("/users", json={"name": "Charlie", "email": "charlie@example.com"})
        self.client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
        self.client.post("/users", json={"name": "Bob", "email": "bob@example.com"})

        search_response = self.client.get("/users?search=ali")
        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(len(search_response.get_json()), 1)
        self.assertEqual(search_response.get_json()[0]["name"], "Alice")

        sort_response = self.client.get("/users?sort=name&order=asc")
        self.assertEqual(sort_response.status_code, 200)
        sorted_names = [user["name"] for user in sort_response.get_json()]
        self.assertEqual(sorted_names, ["Alice", "Bob", "Charlie"])

    def test_update_user(self) -> None:
        create_response = self.client.post(
            "/users",
            json={"name": "Alice Johnson", "email": "alice@example.com"},
        )
        user_id = create_response.get_json()["id"]

        update_response = self.client.put(
            f"/users/{user_id}",
            json={"name": "Alice Smith", "email": "alice.smith@example.com"},
        )

        self.assertEqual(update_response.status_code, 200)
        updated_user = update_response.get_json()
        self.assertEqual(updated_user["name"], "Alice Smith")
        self.assertEqual(updated_user["email"], "alice.smith@example.com")

    def test_delete_user(self) -> None:
        create_response = self.client.post(
            "/users",
            json={"name": "Alice Johnson", "email": "alice@example.com"},
        )
        user_id = create_response.get_json()["id"]

        delete_response = self.client.delete(f"/users/{user_id}")
        self.assertEqual(delete_response.status_code, 200)
        self.assertEqual(
            delete_response.get_json(),
            {"message": "user deleted successfully"},
        )

        get_response = self.client.get(f"/users/{user_id}")
        self.assertEqual(get_response.status_code, 404)

    def test_validation_errors(self) -> None:
        response = self.client.post("/users", json={"name": "", "email": "invalid"})

        self.assertEqual(response.status_code, 400)
        errors = response.get_json()["errors"]
        self.assertTrue(any("name is required" in error for error in errors))
        self.assertTrue(any("email must be a valid email address" in error for error in errors))

    def test_invalid_sort_order_returns_400(self) -> None:
        response = self.client.get("/users?order=sideways")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "order must be either asc or desc"})

    def test_production_app_still_uses_configured_factory(self) -> None:
        self.assertEqual(production_app.config["USER_DATA_FILE"], "data/users.json")


if __name__ == "__main__":
    unittest.main()
