"""Консольная программа «Учёт печатных заказов»."""

from pathlib import Path

from logic import (
    add_record, find_records, set_completed, delete_record, statistics
)
from storage import load_records, save_records

DATA_FILE = Path(__file__).with_name("data.json")


def read_nonnegative_int(prompt):
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
            if number < 0:
                print("Введите целое число не меньше нуля.")
                continue
            return number
        except ValueError:
            print("Некорректный ввод. Введите целое число.")


def read_positive_int(prompt):
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
            if number <= 0:
                print("ID должен быть положительным целым числом.")
                continue
            return number
        except ValueError:
            print("Некорректный ввод. Введите целое число.")


def show_records(records):
    if not records:
        print("Нет записей.")
        return
    print("\nСписок печатных заказов:")
    for record in sorted(records, key=lambda item: item["id"]):
        status = "напечатан" if record["completed"] else "не напечатан"
        print(
            f'ID: {record["id"]} | {record["title"]} | '
            f'Категория: {record["category"]} | '
            f'Страниц: {record["amount"]} | Статус: {status}'
        )


def add_order(records):
    while True:
        title = input("Название заказа: ").strip()
        if title:
            break
        print("Название не должно быть пустым.")
    while True:
        category = input("Категория заказа: ").strip()
        if category:
            break
        print("Категория не должна быть пустой.")
    amount = read_nonnegative_int("Количество страниц: ")
    record = add_record(records, title, category, amount)
    print(f'Заказ добавлен. Его ID: {record["id"]}.')


def search_orders(records):
    query = input("Введите часть названия для поиска: ")
    try:
        found = find_records(records, query)
    except ValueError as error:
        print(error)
        return
    if not found:
        print("Заказы по вашему запросу не найдены.")
    else:
        show_records(found)


def change_status(records):
    record_id = read_positive_int("Введите ID заказа: ")
    print("1 — напечатан")
    print("2 — не напечатан")
    choice = input("Выберите новый статус: ").strip()
    if choice not in ("1", "2"):
        print("Неверный выбор статуса. Данные не изменены.")
        return
    if set_completed(records, record_id, choice == "1"):
        print("Статус заказа изменён.")
    else:
        print("Заказ с таким ID не найден.")


def remove_order(records):
    record_id = read_positive_int("Введите ID заказа для удаления: ")
    if not any(record["id"] == record_id for record in records):
        print("Заказ с таким ID не найден.")
        return
    confirmation = input('Подтвердите удаление (введите "да"): ').strip().casefold()
    if confirmation == "да":
        delete_record(records, record_id)
        print("Заказ удалён.")
    else:
        print("Удаление отменено.")


def show_statistics(records):
    result = statistics(records)
    print("\nСтатистика печатных заказов:")
    print(f'Всего заказов: {result["total"]}')
    print(f'Напечатано: {result["completed"]}')
    print(f'Не напечатано: {result["not_completed"]}')
    print(f'Всего страниц: {result["pages_total"]}')
    print("Количество страниц по категориям:")
    if not result["by_category"]:
        print("Нет данных.")
    else:
        for category, amount in result["by_category"].items():
            print(f"  {category}: {amount}")


def print_menu():
    print("\\n===== УЧЁТ ПЕЧАТНЫХ ЗАКАЗОВ =====")
    print("1. Показать заказы")
    print("2. Добавить заказ")
    print("3. Найти заказ")
    print("4. Изменить статус заказа")
    print("5. Удалить заказ")
    print("6. Показать статистику")
    print("7. Сохранить данные")
    print("8. Выйти")


def main():
    try:
        records = load_records(DATA_FILE)
    except ValueError as error:
        print(f"Ошибка загрузки данных: {error}")
        print("Запуск прекращён. Исходный файл не изменён.")
        return

    if not DATA_FILE.exists():
        print("Файл data.json не найден. Начинаем с пустого списка.")

    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            show_records(records)
        elif choice == "2":
            add_order(records)
        elif choice == "3":
            search_orders(records)
        elif choice == "4":
            change_status(records)
        elif choice == "5":
            remove_order(records)
        elif choice == "6":
            show_statistics(records)
        elif choice == "7":
            try:
                save_records(DATA_FILE, records)
                print("Данные успешно сохранены.")
            except ValueError as error:
                print(error)
        elif choice == "8":
            while True:
                answer = input('Сохранить текущие данные перед выходом? (да/нет): ').strip().casefold()
                if answer == "да":
                    try:
                        save_records(DATA_FILE, records)
                    except ValueError as error:
                        print(error)
                        break
                    print("Данные сохранены. До свидания!")
                    return
                elif answer == "нет":
                    print("Выход без сохранения. До свидания!")
                    return
                else:
                    print('Введите "да" или "нет".')
        else:
            print("Неизвестная команда. Выберите пункт от 1 до 8.")


if __name__ == "__main__":
    main()
