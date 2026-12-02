import json
from pathlib import Path
from models import User


class UserStorage:
    def __init__(self, filename="users.json"):
        path = Path(filename)
        if not path.is_absolute():
            path = Path(__file__).resolve().parent / path
        self.filepath = path

    def load_users(self):
        if not self.filepath.exists():
            return {}

        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Ошибка чтения {self.filepath.name}: {exc}. Запущен пустой список пользователей.")
            return {}

        if not isinstance(raw_data, dict):
            return {}

        users = {}
        for username, user_data in raw_data.items():
            if username == "schedule":
                continue
            if isinstance(user_data, dict):
                users[username] = User.from_dict(username, user_data)
        return users

    def save_users(self, users):
        schedule = {}
        for username, user in users.items():
            for booking in user.bookings:
                day = booking.get("day")
                if day and day not in schedule:
                    schedule[day] = {
                        "user": username,
                        "trainer": booking.get("trainer", ""),
                        "specialty": booking.get("specialty", ""),
                    }

        data_to_save = {"schedule": schedule}
        for username, user in users.items():
            data_to_save[username] = user.to_dict()

        try:
            with open(self.filepath, "w", encoding="utf-8") as file:
                json.dump(data_to_save, file, ensure_ascii=False, indent=2)
            return True
        except OSError as exc:
            print(f"Ошибка сохранения {self.filepath.name}: {exc}")
            return False
