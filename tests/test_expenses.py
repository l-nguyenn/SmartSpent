import os
import unittest
import smartspent
import tempfile
from unittest.mock import patch

class TestLoadExpenses(unittest.TestCase):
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

    def test_missing_file(self):
        # act: execute the function being tested
        result = smartspent.load_expenses()
        # assert: verify that the actual result matches the expected result
        self.assertEqual(result, [])

    def test_csv_with_headers_only(self):
        self._write_csv("date,amount,category,description,recurring\n")

        result = smartspent.load_expenses()
        self.assertEqual(result, [])

    def test_valid_expenses(self):
        self._write_csv(
                "date,amount,category,description,recurring\n"
                "2026-12-07,15.00,Food,Taco Bell,no\n"
                )

        result = smartspent.load_expenses()

        self.assertEqual(len(result), 1)

        expense = result[0]
        self.assertEqual(expense["date"], "2026-12-07")
        self.assertEqual(expense["amount"], 15.00)
        self.assertEqual(expense["category"], "Food")
        self.assertEqual(expense["description"], "Taco Bell")
        self.assertEqual(expense["recurring"], "no")


    def test_missing_required_columns(self):
        self._write_csv(
                "date,category,description,recurring\n"
                "2026-12-07,Food,Taco Bell,no\n"
            )

        with self.assertRaisesRegex(smartspent.ExpenseDataError, "missing required columns"):
            smartspent.load_expenses()

    def test_missing_headers(self):
        self._write_csv("")

        with self.assertRaisesRegex(smartspent.ExpenseDataError, "missing column headers"):
            smartspent.load_expenses()

    def test_invalid_amounts(self):
        invalid_amounts = [
            "abc", "", "0.00", "-15.00",
            "nan", "inf", "-inf"
        ]

        for amount in invalid_amounts:
            with self.subTest(amount=amount):
                self._write_csv(
                    "date,amount,category,description,recurring\n"
                    f"2026-12-07,{amount},Food,Taco Bell,no\n")
                with self.assertRaises(smartspent.ExpenseDataError):
                    smartspent.load_expenses()

class TestMain(unittest.TestCase):
    def test_startup_with_invalid_expenses(self):
        with (
            patch("smartspent.load_recurring", side_effect=smartspent.ExpenseDataError("Invalid monetary amount")),
            patch("builtins.input", side_effect=AssertionError("Unexpected input")) as mock_input,
            patch("builtins.print") as mock_print,
        ):
            smartspent.main()
            mock_input.assert_not_called()
            mock_print.assert_called_once_with(
                "\nError: Invalid monetary amount\n"
                "Please correct expenses.csv before restarting SmartSpent."
            )


    def test_menu_with_invalid_expenses(self):
        with (
            patch("smartspent.load_recurring", return_value=None),
            patch("builtins.input", side_effect=["6"]) as mock_input,
            patch("smartspent.view_all_expenses", side_effect=smartspent.ExpenseDataError("Invalid monetary amount")) as mock_view,
            patch("builtins.print") as mock_print,
        ):
            smartspent.main()
            mock_input.assert_called_once()
            mock_view.assert_called_once()
            mock_print.assert_any_call(
                "\nError: Invalid monetary amount\n"
                "Please correct expenses.csv before restarting SmartSpent."
            )