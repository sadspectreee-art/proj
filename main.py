import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

from ai_coach import *
from models import *
from storage import *

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

BANNER = r"""
              ____  ____  _____ ____ _____ ____  _____      
             / ___||  _ \| ____/ ___|_   _|  _ \| ____|  
             \___ \| |_) |  _|| |     | | | |_) |  _|   
              ___) |  __/| |__| |___  | | |  _ <| |___  
             |____/|_|   |_____\____| |_| |_| \_\_____|  
                     [ Ф И Т Н Е С - К Л У Б ]
"""


def print_banner():
    print(BANNER)


def validate_username(username, users):
    cleaned = username.strip()
    if cleaned.lower() == ADMIN_USERNAME:
        return "Этот логин зарезервирован системой."
    if len(cleaned) < 3:
        return "Логин должен содержать минимум 3 символа."
    if " " in cleaned:
        return "Логин не должен содержать пробелов."
    if cleaned in users:
        return "Этот логин уже занят. Выберите другой."
    return None


def register_user(users, storage):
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


def login_or_register(users, storage):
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

            if username == ADMIN_USERNAME:
                if password == ADMIN_PASSWORD:
                    print("\nВход выполнен: кабинет администратора.")
                    return "ADMIN"
                print("Неверный пароль администратора.")
                continue

            user = users.get(username)
            if user is None:
                print("Пользователь с таким логином не найден.")
                answer = input("Хотите зарегистрировать новый аккаунт? (д/н): ").strip().lower()
                if answer in ("д", "да"):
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


def print_user_details(username, user):
    print(f"\n--- Профиль клиента: {username} ---")
    print(f"Записей на неделю: {len(user.bookings)}")
    if user.bookings:
        for idx, item in enumerate(user.bookings, start=1):
            print(
                f"  {idx}. {item.get('day')} — {item.get('trainer')} ({item.get('specialty')})"
            )
    else:
        print("  Нет записей.")

    print(f"Пройдено курсов: {len(user.completed_courses)}")
    if user.completed_courses:
        titles = [
            COURSES[cid]["title"] if cid in COURSES else f"Курс #{cid}"
            for cid in user.completed_courses
        ]
        print("  Курсы:", ", ".join(titles))
    else:
        print("  Нет пройденных курсов.")

    print(f"Запросов к ИИ: {len(user.ai_history)}")
    if user.ai_history:
        for idx, entry in enumerate(user.ai_history, start=1):
            print(f"  {idx}. {entry}")
    else:
        print("  История пуста.")


def show_all_users_admin(users):
    print("\n--- Список всех зарегистрированных клиентов ---")
    if not users:
        print("Пользователей пока нет.")
        return

    for idx, (username, user) in enumerate(users.items(), start=1):
        days = [b.get("day", "") for b in user.bookings if b.get("day")]
        days_text = ", ".join(days) if days else "нет"
        print(
            f"{idx}. {username} | записей: {len(user.bookings)} ({days_text}) | "
            f"курсов: {len(user.completed_courses)} | запросов к ИИ: {len(user.ai_history)}"
        )


def inspect_user_admin(users):
    if not users:
        print("\nПользователей пока нет.")
        return

    usernames = list(users.keys())
    show_all_users_admin(users)
    choice = input("\nВведите логин или номер клиента для подробного просмотра: ").strip()
    if not choice:
        return

    target_name = None
    if choice.isdigit():
        num = int(choice)
        if 1 <= num <= len(usernames):
            target_name = usernames[num - 1]
    elif choice in users:
        target_name = choice

    if target_name is None:
        print("Клиент не найден.")
        return

    print_user_details(target_name, users[target_name])


def delete_user_admin(users, storage):
    if not users:
        print("\nУдалять некого — список клиентов пуст.")
        return

    usernames = list(users.keys())
    show_all_users_admin(users)
    choice = input("\nВведите логин или номер клиента для удаления (Enter — отмена): ").strip()
    if not choice:
        return

    target_name = None
    if choice.isdigit():
        num = int(choice)
        if 1 <= num <= len(usernames):
            target_name = usernames[num - 1]
    elif choice in users:
        target_name = choice

    if target_name is None:
        print("Клиент с таким логином/номером не найден.")
        return

    confirm = input(f"Точно удалить аккаунт «{target_name}» и все его данные? (д/н): ").strip().lower()
    if confirm not in ("д", "да", "y", "yes"):
        print("Удаление отменено.")
        return

    del users[target_name]
    storage.save_users(users)
    print(f"Аккаунт «{target_name}» удалён, расписание и users.json обновлены.")


def admin_cabinet(users, storage):
    while True:
        print("\n===== КАБИНЕТ АДМИНИСТРАТОРА (SPECTRE CLUB) =====")
        print("1. Посмотреть список всех пользователей")
        print("2. Подробно посмотреть данные пользователя")
        print("3. Удалить пользователя")
        print("4. Выйти из кабинета администратора")

        choice = input("Выберите действие (1-4): ").strip()

        if choice == "1":
            show_all_users_admin(users)
        elif choice == "2":
            inspect_user_admin(users)
        elif choice == "3":
            delete_user_admin(users, storage)
        elif choice == "4":
            print("Выход из кабинета администратора.")
            break
        else:
            print("Введите число от 1 до 4.")


def find_day_booking(day, users):
    for owner_name, owner_user in users.items():
        for item in owner_user.bookings:
            if item.get("day") == day:
                return {
                    "user": owner_name,
                    "trainer": item.get("trainer", ""),
                    "specialty": item.get("specialty", ""),
                }
    return None


def book_trainer(user, users, storage):
    print("\n--- Запись к тренеру на неделю (общая база расписания) ---")
    for idx, day in enumerate(DAYS_OF_WEEK, start=1):
        busy = find_day_booking(day, users)
        if busy:
            status = f"[ЗАНЯТО: {busy['user']} -> {busy['trainer']}]"
        else:
            status = "[Свободно]"
        print(f"{idx}. {day} {status}")

    try:
        day_num = int(input("Выберите день недели (1-7): ").strip())
    except ValueError:
        print("Ошибка: нужно ввести число от 1 до 7.")
        return

    if day_num < 1 or day_num > len(DAYS_OF_WEEK):
        print("Неверный номер дня недели.")
        return

    selected_day = DAYS_OF_WEEK[day_num - 1]
    existing = find_day_booking(selected_day, users)
    if existing is not None:
        print(
            f"На {selected_day} уже есть запись (клиент: {existing['user']}, "
            f"тренер: {existing['trainer']}). Выберите другой день."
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


def show_and_cancel_bookings(user, users, storage):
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
    print(f"Запись на {removed.get('day')} к тренеру {removed.get('trainer')} отменена. День снова свободен.")


def browse_courses(user, users, storage):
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


def ask_ai_coach(user, users, storage, coach):
    print("\n--- Консультация с ИИ-тренером ---")
    question = input("Задайте вопрос (например, сколько отжиманий делать при весе 50 кг): ").strip()
    if not question:
        print("Вопрос не введён.")
        return

    answer = coach.ask(question)
    print(f"\nОтвет тренера:\n{answer}")

    user.ai_history.append(f"Вопрос: {question} | Ответ: {answer}")
    storage.save_users(users)


def show_ai_history(user):
    print("\n--- История ваших запросов к ИИ ---")
    if not user.ai_history:
        print("История запросов пока пуста.")
        return
    for idx, entry in enumerate(user.ai_history, start=1):
        print(f"{idx}. {entry}")


def user_cabinet(user, users, storage, coach):
    while True:
        print(f"\n===== ЛИЧНЫЙ КАБИНЕТ: {user.username} =====")
        print("1. Записаться к тренеру на день недели")
        print("2. Мои записи на неделю / отмена записи")
        print("3. Онлайн-курсы и книги")
        print("4. Спросить нейросеть / 1ИИ-тренера")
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


def main():
    storage = UserStorage("users.json")
    coach = AICoach(model_name="gemini-3.5-flash")

    while True:
        users = storage.load_users()
        session = login_or_register(users, storage)
        if session is None:
            print("До встречи на тренировках!")
            break
        if session == "ADMIN":
            admin_cabinet(users, storage)
        else:
            user_cabinet(session, users, storage, coach)


if __name__ == "__main__":
    main()
