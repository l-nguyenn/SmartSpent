import os
import unittest
import smartspent
import tempfile
from unittest.mock import patch
from datetime import date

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

    def test_invalid_dates(self):
        invalid_dates = [
            "2026-02-30", "2026-13-01", "12/07/2026",
            "20261207", "2026-W49-1", ""
        ]

        for date in invalid_dates:
            with self.subTest(date=date):
                self._write_csv(
                    "date,amount,category,description,recurring\n"
                    f"{date},15.00,Food,Taco Bell,no\n"
                )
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

class TestAddExpense(unittest.TestCase):
    def setUp(self):
            self.temp_dir = tempfile.TemporaryDirectory()
            self.addCleanup(self.temp_dir.cleanup)

            self.file_path = os.path.join(
                self.temp_dir.name, "expenses.csv"
            )

            self.patcher = patch("smartspent.FILE_NAME", self.file_path)
            self.patcher.start()
            self.addCleanup(self.patcher.stop)

    def test_expense_date_conversion(self):
        with (
            patch("builtins.input", side_effect=[
                "15.00",
                "1",
                "Taco Bell",
                "12/07/2026",
                "no"
            ]),
            patch("builtins.print")
        ):
            smartspent.add_expense()
            result = smartspent.load_expenses()
            self.assertEqual(len(result), 1)
            expense = result[0]
            self.assertEqual(expense['date'], "2026-12-07")

    def test_default_expense_date(self):
        with (
            patch("builtins.input", side_effect=[
                "15.00",
                "1",
                "Taco Bell",
                "",
                "no"
            ]),
            patch("builtins.print")
        ):
            smartspent.add_expense()
            result = smartspent.load_expenses()
            self.assertEqual(len(result), 1)
            expense = result[0]
            self.assertEqual(expense['date'], date.today().isoformat())

    def test_invalid_date_input(self):
        with (
            patch("builtins.input", side_effect=[
                "15.00",
                "1",
                "Taco Bell",
                "02/30/2026",
                "12/07/2026",
                "no",
            ]),
            patch("builtins.print") as mock_print
        ):
            smartspent.add_expense()

            result = smartspent.load_expenses()
            self.assertEqual(len(result), 1)

            expense = result[0]
            self.assertEqual(expense['date'], "2026-12-07")

            mock_print.assert_any_call(
                "Invalid format. Please use MM/DD/YYYY (e.g., 01/01/2026)."
            )

class TestLoadRecurring(unittest.TestCase):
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

    def test_recurring_expense_generation(self):
        self._write_csv(
            "date,amount,category,description,recurring\n"
            "2020-01-01,12.99,Entertainment,Apple Music,yes"
        )

        smartspent.load_recurring()
        result = smartspent.load_expenses()

        self.assertEqual(len(result), 2)

        original_expense = result[0]
        new_expense = result[1]

        self.assertEqual(original_expense['date'], "2020-01-01")
        self.assertEqual(
            new_expense['date'],
            date.today().replace(day=1).isoformat()
        )

        self.assertEqual(new_expense['amount'], original_expense['amount'])
        self.assertEqual(new_expense['category'], original_expense['category'])
        self.assertEqual(new_expense['description'], original_expense['description'])
        self.assertEqual(new_expense['recurring'], original_expense['recurring'])

    def test_recurring_expense_duplicate_prevention(self):
        current_date = date.today().replace(day=1).isoformat()

        self._write_csv(
            "date,amount,category,description,recurring\n"
            f"{current_date},12.99,Entertainment,Apple Music,yes"
        )

        smartspent.load_recurring()
        result = smartspent.load_expenses()

        self.assertEqual(len(result), 1)

        expense = result[0]
        self.assertEqual(expense['date'], current_date)
        self.assertEqual(expense['description'], "Apple Music")

class TestCheckBudget(unittest.TestCase):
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

    def test_monthly_budget_filtering(self):
        current_date = date.today().isoformat()

        self._write_csv(
            "date,amount,category,description,recurring\n"
            f"{current_date},50.00,Food,Groceries,no\n"
            f"{current_date},25.00,Transportation,Gas,no\n"
            "2020-01-01,100.00,Entertainment,Concert,no\n"
        )

        with(
            patch("smartspent.load_budget", return_value=200.00),
            patch("builtins.print") as mock_print
        ):
            smartspent.check_budget()

            mock_print.assert_any_call("Monthly Budget: $200.0")
            mock_print.assert_any_call("Total Spent: $75.0")
            mock_print.assert_any_call("Remaining Budget: $125.0")
            mock_print.assert_any_call("You are within your budget.")

class TestShowSummary(unittest.TestCase):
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

    def test_monthly_summary_filtering(self):
        current_date = date.today().isoformat()

        self._write_csv(
            "date,amount,category,description,recurring\n"
            f"{current_date},50.00,Food,Groceries,no\n"
            f"{current_date},25.00,Transportation,Gas,no\n"
            "2020-01-01,100.00,Entertainment,Concert,no\n"
        )

        with patch("builtins.print") as mock_print:
            smartspent.show_summary()

            mock_print.assert_any_call(f"\n--- Spending Summary for {date.today().strftime('%m/%Y')} ---")
            mock_print.assert_any_call("Total spent: $75.0")
            mock_print.assert_any_call("Food: $50.0 (66.67%)")
            mock_print.assert_any_call("Transportation: $25.0 (33.33%)")

class TestViewAllExpenses(unittest.TestCase):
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

    def test_expense_date_display(self):
        self._write_csv(
            "date,amount,category,description,recurring\n"
            "2026-12-07,15.00,Food,Taco Bell, no\n"
        )

        with patch("builtins.print") as mock_print:
            smartspent.view_all_expenses()

            mock_print.assert_any_call("Date: 12/07/2026")
