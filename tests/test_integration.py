import os
import tempfile
import unittest
import smartspent
from unittest.mock import patch

class TestExpenseIntegration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file_path = os.path.join(
            self.temp_dir.name, "expenses.csv"
        )

        self.patcher = patch("smartspent.FILE_NAME", self.file_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def _write_csv(self, content):
        with open(self.file_path, "w", encoding="utf-8") as file:
            file.write(content)


    def test_startup_with_corrupted_csv(self):
        csv_content = [
            "date,amount,category,description,recurring",
            "2026-12-08,15.00,Food,Lunch,no",
            "2026-12-08,abc,Entertainment,Netflix,yes"
        ]

        contents = "\n".join(csv_content)
        self._write_csv(contents)

        with (
            patch("builtins.input", side_effect=AssertionError("Unexpected input")) as mock_input,
            patch("builtins.print") as mock_print,
        ):
            smartspent.main()
            mock_input.assert_not_called()
            mock_print.assert_called_once_with(
                "\nError: CSV line 3: Invalid monetary amount.\n"
                "Please correct expenses.csv before restarting SmartSpent."
            )

        with open(self.file_path, "r", encoding="utf-8") as file:
            actual_contents = file.read()
        self.assertEqual(contents, actual_contents)
