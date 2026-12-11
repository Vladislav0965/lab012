"""Автоматические тесты чтения и записи JSON."""

import json
import tempfile
import unittest
from pathlib import Path

from storage import load_records, save_records


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"id": 1, "title": "Печать документа", "category": "Документы",
             "amount": 12, "completed": True}
        ]

    def test_missing_file_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(load_records(Path(directory) / "missing.json"), [])

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            save_records(path, self.records)
            self.assertEqual(load_records(path), self.records)

    def test_broken_json_rejected_and_file_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            original = "{ broken json"
            path.write_text(original, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_records(path)
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_wrong_structure_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_records(path)


if __name__ == "__main__":
    unittest.main()
