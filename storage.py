"""Чтение и запись данных учёта печатных заказов в JSON."""

import json
from pathlib import Path

from logic import validate_records


def load_records(path):
    """Загружает и проверяет JSON. Если файла нет, возвращает пустой список."""
    path = Path(path)
    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)
    except UnicodeDecodeError as error:
        raise ValueError(f"Неверная кодировка файла: {error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Повреждённый JSON: {error}") from error
    except OSError as error:
        raise ValueError(f"Не удалось прочитать файл: {error}") from error

    validate_records(records)
    return records


def save_records(path, records):
    """Проверяет и сохраняет список в UTF-8 JSON."""
    validate_records(records)
    path = Path(path)
    try:
        with path.open("w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=4)
            file.write("\n")
    except OSError as error:
        raise ValueError(f"Не удалось сохранить файл: {error}") from error
