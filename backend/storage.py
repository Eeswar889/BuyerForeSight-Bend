from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import User, utc_now_iso


class UserStorage:
    def __init__(self, file_path: str = "data/users.json") -> None:
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self._write_users([])

    def _read_users(self) -> list[dict[str, Any]]:
        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _write_users(self, users: list[dict[str, Any]]) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(users, file, indent=2)

    def list_users(
        self,
        search: str | None = None,
        sort_by: str | None = None,
        order: str = "asc",
    ) -> list[dict[str, Any]]:
        users = self._read_users()

        if search:
            term = search.strip().lower()
            users = [
                user
                for user in users
                if term in user["name"].lower() or term in user["email"].lower()
            ]

        if sort_by in {"name", "email", "created_at", "updated_at"}:
            reverse = order == "desc"
            users.sort(key=lambda item: item.get(sort_by, ""), reverse=reverse)

        return users

    def get_user(self, user_id: str) -> dict[str, Any] | None:
        return next((user for user in self._read_users() if user["id"] == user_id), None)

    def create_user(self, name: str, email: str) -> dict[str, Any]:
        users = self._read_users()
        user = User(name=name, email=email).to_dict()
        users.append(user)
        self._write_users(users)
        return user

    def update_user(self, user_id: str, name: str, email: str) -> dict[str, Any] | None:
        users = self._read_users()
        for index, user in enumerate(users):
            if user["id"] == user_id:
                users[index] = {
                    **user,
                    "name": name,
                    "email": email,
                    "updated_at": utc_now_iso(),
                }
                self._write_users(users)
                return users[index]
        return None

    def delete_user(self, user_id: str) -> bool:
        users = self._read_users()
        remaining_users = [user for user in users if user["id"] != user_id]
        if len(remaining_users) == len(users):
            return False

        self._write_users(remaining_users)
        return True
