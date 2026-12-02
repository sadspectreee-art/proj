from typing import Dict, List, Optional

COURSES = {
    "1": {
        "title": "Основы техники базовых упражнений",
        "summary": (
            "Держите спину нейтрально, не задерживайте дыхание на усилии "
            "и начинайте с лёгкого веса или веса собственного тела."
        ),
    },
    "2": {
        "title": "Питание и восстановление",
        "summary": (
            "Для восстановления важны белок в рационе, 7–9 часов сна "
            "и вода в течение дня."
        ),
    },
    "3": {
        "title": "Домашние тренировки без инвентаря",
        "summary": (
            "Отжимания, приседания, выпады и планка 3–4 круга по самочувствию "
            "отлично подходят для старта."
        ),
    },
}

TRAINERS = {
    "1": {"name": "Анна", "specialty": "Силовые тренировки"},
    "2": {"name": "Максим", "specialty": "Функциональный тренинг"},
    "3": {"name": "Елена", "specialty": "Растяжка и осанка"},
}

DAYS_OF_WEEK = [
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота",
    "Воскресенье",
]


class User:
    def __init__(
        self,
        username: str,
        password: str,
        bookings: Optional[List[Dict]] = None,
        completed_courses: Optional[List[str]] = None,
        ai_history: Optional[List[str]] = None,
    ):
        self.username = username
        self.password = password
        self.bookings = bookings if bookings is not None else []
        self.completed_courses = completed_courses if completed_courses is not None else []
        self.ai_history = ai_history if ai_history is not None else []

    def to_dict(self) -> Dict:
        return {
            "password": self.password,
            "bookings": self.bookings,
            "completed_courses": self.completed_courses,
            "ai_history": self.ai_history,
        }

    @classmethod
    def from_dict(cls, username: str, data: Dict) -> "User":
        return cls(
            username=username,
            password=data.get("password", ""),
            bookings=data.get("bookings", []),
            completed_courses=data.get("completed_courses", []),
            ai_history=data.get("ai_history", []),
        )
