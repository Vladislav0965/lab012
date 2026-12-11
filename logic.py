"""Логика учёта печатных заказов."""

REQUIRED_KEYS = {"id", "title", "category", "amount", "completed"}


def validate_records(records):
    """Проверяет весь список записей; возвращает True или вызывает ValueError."""
    if not isinstance(records, list):
        raise ValueError("Корень JSON должен быть списком.")

    seen_ids = set()
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Запись №{index} должна быть объектом (словарём).")

        missing = REQUIRED_KEYS - record.keys()
        if missing:
            raise ValueError(
                f"В записи №{index} отсутствуют обязательные поля: "
                + ", ".join(sorted(missing))
            )

        record_id = record["id"]
        if isinstance(record_id, bool) or not isinstance(record_id, int) or record_id <= 0:
            raise ValueError(f"В записи №{index} поле id должно быть положительным целым числом.")
        if record_id in seen_ids:
            raise ValueError(f"Обнаружен повторяющийся ID: {record_id}.")
        seen_ids.add(record_id)

        for field in ("title", "category"):
            value = record[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"В записи №{index} поле {field} должно быть непустой строкой."
                )

        amount = record["amount"]
        if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
            raise ValueError(
                f"В записи №{index} поле amount должно быть целым числом не меньше нуля."
            )

        if not isinstance(record["completed"], bool):
            raise ValueError(f"В записи №{index} поле completed должно быть bool.")

    return True


def add_record(records, title, category, amount):
    """Добавляет заказ; изменяет список и возвращает созданную запись."""
    title = title.strip() if isinstance(title, str) else ""
    category = category.strip() if isinstance(category, str) else ""
    if not title:
        raise ValueError("Название заказа не должно быть пустым.")
    if not category:
        raise ValueError("Категория не должна быть пустой.")
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise ValueError("Количество страниц должно быть целым числом не меньше нуля.")

    new_id = max((record["id"] for record in records), default=0) + 1
    record = {
        "id": new_id,
        "title": title,
        "category": category,
        "amount": amount,
        "completed": False,
    }
    records.append(record)
    return record


def find_records(records, query):
    """Ищет по непустой подстроке названия без учёта регистра; список не меняет."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Поисковый запрос не должен быть пустым.")
    needle = query.strip().casefold()
    return [record for record in records if needle in record["title"].casefold()]


def set_completed(records, record_id, completed):
    """Устанавливает статус заказа; True при успехе, False если ID не найден."""
    if not isinstance(completed, bool):
        raise ValueError("Статус должен быть True или False.")
    for record in records:
        if record["id"] == record_id:
            record["completed"] = completed
            return True
    return False


def delete_record(records, record_id):
    """Удаляет заказ; True при успехе, False если ID не найден."""
    for index, record in enumerate(records):
        if record["id"] == record_id:
            del records[index]
            return True
    return False


def statistics(records):
    """Возвращает статистику текущего списка, не изменяя исходные записи."""
    total = len(records)
    completed = sum(1 for record in records if record["completed"] is True)
    pages_total = sum(record["amount"] for record in records)
    by_category = {}
    for record in records:
        category = record["category"].strip()
        by_category[category] = by_category.get(category, 0) + record["amount"]

    return {
        "total": total,
        "completed": completed,
        "not_completed": total - completed,
        "pages_total": pages_total,
        "by_category": dict(sorted(by_category.items(), key=lambda item: item[0].casefold())),
    }
