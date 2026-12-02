import json
from pathlib import Path
from typing import Dict
from models import User


class UserStorage:
    def __init__(self, filename: str = "users.json"):
        path = Path(filename)
        if not path.is_absolute():
            path = Path(__file__).resolve().parent / path
        self.filepath = path

    def load_users(self) -> Dict[str, User]:
        if not self.filepath.exists():
            return {}

        try:
            with self.filepath.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Ошибка чтения {self.filepath.name}: {exc}. Запущен пустой список пользователей.")
            return {}

        if not isinstance(raw_data, dict):
            return {}

        users: Dict[str, User] = {}
        for username, user_data in raw_data.items():
            if isinstance(user_data, dict):
                users[username] = User.from_dict(username, user_data)
        return users

    def save_users(self, users: Dict[str, User]) -> bool:
        data_to_save = {username: user.to_dict() for username, user in users.items()}
        try:
            with self.filepath.open("w", encoding="utf-8") as file:
                json.dump(data_to_save, file, ensure_ascii=False, indent=2)
            return True
        except OSError as exc:
            print(f"Ошибка сохранения {self.filepath.name}: {exc}")
            return False
