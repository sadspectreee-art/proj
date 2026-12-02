import warnings
from typing import Dict, Optional

warnings.filterwarnings("ignore", category=FutureWarning)

from ai_coach import AICoach
from models import COURSES, DAYS_OF_WEEK, TRAINERS, User
from storage import UserStorage

BANNER = r"""
              ____  ____  _____ ____ _____ ____  _____      
             / ___||  _ \| ____/ ___|_   _|  _ \| ____|  
             \___ \| |_) |  _|| |     | | | |_) |  _|   
              ___) |  __/| |__| |___  | | |  _ <| |___  
             |____/|_|   |_____\____| |_| |_| \_\_____|  
                     [ Ф И Т Н Е С - К Л У Б ]
"""


def print_banner() -> None:
    print(BANNER)


def validate_username(username: str, users: Dict[str, User]) -> Optional[str]:
    cleaned = username.strip()
    if len(cleaned) < 3:
        return "Логин должен содержать минимум 3 символа."
    if " " in cleaned:
        return "Логин не должен содержать пробелов."
    if cleaned in users:
        return "Этот логин уже занят. Выберите другой."
    return None


def register_user(users: Dict[str, User], storage: UserStorage) -> Optional[User]:
    print("\n--- Регистрация нового клиента ---")
    username = input("Придумайте логин (без пробелов, от 3 символов): ").strip()
    error = validate_username(username, users)
    if error:
        print(f"Ошибка: {error}")
        return None

    password = input("Придумайте пароль (минимум 4 символа): ").strip()
    if len(password) < 4:
        print("Ошибка: пароль должен содержать минимум 4 символа.")
        return None

    new_user = User(username=username, password=password)
    users[username] = new_user
    storage.save_users(users)
    print(f"Аккаунт «{username}» создан и сохранён.")
    return new_user


def login_or_register(users: Dict[str, User], storage: UserStorage) -> Optional[User]:
    print_banner()
    while True:
        print("\n===== ФИТНЕС-КЛУБ: ВХОД В ЛИЧНЫЙ КАБИНЕТ =====")
        print("1. Войти по логину и паролю")
        print("2. Зарегистрироваться")
        print("3. Выход из программы")
        choice = input("Выберите действие (1-3): ").strip()

        if choice == "1":
            username = input("Логин: ").strip()
            password = input("Пароль: ").strip()

            user = users.get(username)
            if user is None:
                print("Пользователь с таким логином не найден.")
                answer = input("Хотите зарегистрировать новый аккаунт? (д/н): ").strip().lower()
                if answer in ("д", "да", "y", "yes"):
                    created = register_user(users, storage)
                    if created:
                        return created
            elif user.password == password:
                print(f"\nС возвращением, {user.username}!")
                return user
            else:
                print("Неверный пароль.")

        elif choice == "2":
            created = register_user(users, storage)
            if created:
                return created

        elif choice == "3":
            return None

        else:
            print("Введите число от 1 до 3.")


def book_trainer(user: User, users: Dict[str, User], storage: UserStorage) -> None:
    print("\n--- Запись к тренеру на неделю ---")
    for idx, day in enumerate(DAYS_OF_WEEK, start=1):
        print(f"{idx}. {day}")

    try:
        day_num = int(input("Выберите день недели (1-7): ").strip())
    except ValueError:
        print("Ошибка: нужно ввести число от 1 до 7.")
        return

    if day_num < 1 or day_num > len(DAYS_OF_WEEK):
        print("Неверный номер дня недели.")
        return

    selected_day = DAYS_OF_WEEK[day_num - 1]

    for item in user.bookings:
        if item.get("day") == selected_day:
            print(
                f"На {selected_day} у вас уже есть запись к тренеру {item.get('trainer')}."
            )
            return

    print("\nДоступные тренеры:")
    for key, info in TRAINERS.items():
        print(f"{key}. {info['name']} — {info['specialty']}")

    trainer_choice = input("Выберите тренера (1-3): ").strip()
    trainer_info = TRAINERS.get(trainer_choice)
    if trainer_info is None:
        print("Неверный выбор тренера.")
        return

    user.bookings.append(
        {
            "day": selected_day,
            "trainer": trainer_info["name"],
            "specialty": trainer_info["specialty"],
        }
    )
    storage.save_users(users)
    print(
        f"Вы записаны на {selected_day} к тренеру {trainer_info['name']} "
        f"({trainer_info['specialty']})."
    )


def show_and_cancel_bookings(user: User, users: Dict[str, User], storage: UserStorage) -> None:
    print(f"\n--- Расписание на неделю ({user.username}) ---")
    if not user.bookings:
        print("У вас пока нет записей на неделю.")
        return

    for idx, item in enumerate(user.bookings, start=1):
        print(
            f"{idx}. {item.get('day')} — {item.get('trainer')} ({item.get('specialty')})"
        )

    cancel_ans = input("Хотите отменить запись? Введите номер или нажмите Enter: ").strip()
    if not cancel_ans:
        return

    try:
        num = int(cancel_ans)
    except ValueError:
        print("Введите корректный номер записи.")
        return

    if num < 1 or num > len(user.bookings):
        print("Записи с таким номером нет.")
        return

    removed = user.bookings.pop(num - 1)
    storage.save_users(users)
    print(f"Запись на {removed.get('day')} к тренеру {removed.get('trainer')} отменена.")


def browse_courses(user: User, users: Dict[str, User], storage: UserStorage) -> None:
    while True:
        print("\n--- Онлайн-курсы и материалы ---")
        for key, course in COURSES.items():
            mark = "[Пройден]" if key in user.completed_courses else "[Не пройден]"
            print(f"{key}. {course['title']} {mark}")
        print("0. Назад в кабинет")

        choice = input("Выберите курс для чтения: ").strip()
        if choice == "0":
            break

        course = COURSES.get(choice)
        if course is None:
            print("Такого курса нет.")
            continue

        print(f"\n=== {course['title']} ===")
        print(course["summary"])

        if choice not in user.completed_courses:
            done = input("Отметить курс как пройденный? (д/н): ").strip().lower()
            if done in ("д", "да", "y", "yes"):
                user.completed_courses.append(choice)
                storage.save_users(users)
                print("Курс отмечен как пройденный.")


def ask_ai_coach(user: User, users: Dict[str, User], storage: UserStorage, coach: AICoach) -> None:
    print("\n--- Консультация с ИИ-тренером ---")
    question = input("Задайте вопрос (например, сколько отжиманий делать при весе 50 кг): ").strip()
    if not question:
        print("Вопрос не введён.")
        return

    answer = coach.ask(question)
    print(f"\nОтвет тренера:\n{answer}")

    user.ai_history.append(f"Вопрос: {question} | Ответ: {answer}")
    storage.save_users(users)


def show_ai_history(user: User) -> None:
    print("\n--- История ваших запросов к ИИ ---")
    if not user.ai_history:
        print("История запросов пока пуста.")
        return
    for idx, entry in enumerate(user.ai_history, start=1):
        print(f"{idx}. {entry}")


def user_cabinet(user: User, users: Dict[str, User], storage: UserStorage, coach: AICoach) -> None:
    while True:
        print(f"\n===== ЛИЧНЫЙ КАБИНЕТ: {user.username} =====")
        print("1. Записаться к тренеру на день недели")
        print("2. Мои записи на неделю / отмена записи")
        print("3. Онлайн-курсы и книги")
        print("4. Спросить нейросеть / ИИ-тренера")
        print("5. История запросов к ИИ")
        print("6. Выйти из аккаунта")

        choice = input("Выберите пункт (1-6): ").strip()

        if choice == "1":
            book_trainer(user, users, storage)
        elif choice == "2":
            show_and_cancel_bookings(user, users, storage)
        elif choice == "3":
            browse_courses(user, users, storage)
        elif choice == "4":
            ask_ai_coach(user, users, storage, coach)
        elif choice == "5":
            show_ai_history(user)
        elif choice == "6":
            print(f"Выход из аккаунта «{user.username}».")
            break
        else:
            print("Введите число от 1 до 6.")


def main() -> None:
    storage = UserStorage("users.json")
    coach = AICoach()

    while True:
        users = storage.load_users()
        current_user = login_or_register(users, storage)
        if current_user is None:
            print("До встречи на тренировках!")
            break
        user_cabinet(current_user, users, storage, coach)


if __name__ == "__main__":
    main()
