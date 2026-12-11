"""Автоматические тесты логики проекта."""

import unittest

from logic import (
    validate_records, add_record, find_records, set_completed,
    delete_record, statistics
)


class LogicTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"id": 1, "title": "Печать отчёта", "category": "Документы",
             "amount": 4, "completed": False},
            {"id": 2, "title": "Печать реферата", "category": "Учёба",
             "amount": 2, "completed": True},
        ]

    def test_validate_records(self):
        self.assertTrue(validate_records(self.records))

    def test_empty_list(self):
        self.assertEqual(statistics([]), {
            "total": 0, "completed": 0, "not_completed": 0,
            "pages_total": 0, "by_category": {}
        })

    def test_add_strips_spaces_and_uses_next_id(self):
        record = add_record(self.records, "  Python  ", " Учёба ", 5)
        self.assertEqual(record["id"], 3)
        self.assertEqual(record["title"], "Python")
        self.assertEqual(record["category"], "Учёба")
        self.assertFalse(record["completed"])

    def test_repeated_titles_are_allowed(self):
        add_record(self.records, "Печать отчёта", "Документы", 1)
        self.assertEqual(len(self.records), 3)

    def test_find_case_insensitive(self):
        self.assertEqual(len(find_records(self.records, "ОТЧ")), 1)

    def test_empty_search_rejected(self):
        with self.assertRaises(ValueError):
            find_records(self.records, "  ")

    def test_set_status_and_unknown_id(self):
        self.assertTrue(set_completed(self.records, 1, True))
        self.assertTrue(self.records[0]["completed"])
        before = [dict(item) for item in self.records]
        self.assertFalse(set_completed(self.records, 99, True))
        self.assertEqual(self.records, before)

    def test_delete_keeps_ids_and_next_id(self):
        self.assertTrue(delete_record(self.records, 1))
        self.assertEqual(self.records[0]["id"], 2)
        new_record = add_record(self.records, "Новый заказ", "Другое", 0)
        self.assertEqual(new_record["id"], 3)
        self.assertFalse(delete_record(self.records, 100))

    def test_statistics_by_category(self):
        result = statistics(self.records)
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["completed"], 1)
        self.assertEqual(result["not_completed"], 1)
        self.assertEqual(result["pages_total"], 6)
        self.assertEqual(result["by_category"], {"Документы": 4, "Учёба": 2})

    def test_category_whitespace_is_trimmed_for_statistics(self):
        self.records[1]["category"] = " Документы "
        self.assertEqual(statistics(self.records)["by_category"], {"Документы": 6})

    def test_strict_types(self):
        invalid = [dict(self.records[0], amount=True)]
        with self.assertRaises(ValueError):
            validate_records(invalid)
        invalid = [dict(self.records[0], completed=1)]
        with self.assertRaises(ValueError):
            validate_records(invalid)

    def test_duplicate_ids_rejected(self):
        invalid = self.records + [dict(self.records[0], title="Другой заказ")]
        with self.assertRaises(ValueError):
            validate_records(invalid)


if __name__ == "__main__":
    unittest.main()
