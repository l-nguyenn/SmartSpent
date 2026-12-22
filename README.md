# SmartSpent

SmartSpent is a command-line personal finance application written in Python. I originally developed this application as my final project for ITEC 2120 at Georgia Gwinnett College.

The goal of SmartSpent is to help users track their daily expenses, manage monthly budgets, and better understand their spending habits.

I continue to develop SmartSpent as a personal project to improve my programming skills and gain practical experience with software development.

## Features

- Add and track expenses.
- View monthly spending summaries by category.
- Set and monitor a monthly budget.
- Receive budget warnings.
- Record recurring expenses.
- View expense history.
- Save expense and budget data locally.
- Validate stored expense data.
- Handle invalid or corrupted expense files without overwriting existing data.

## Application Preview

The following screenshots demonstrate SmartSpent using fictional financial data.

### Main Menu

![Main Menu](docs/images/main-menu.png)

### Monthly Spending Summary

![Monthly Spending Summary](docs/images/spending-summary.png)

### Budget Report

![Budget Report](docs/images/budget-warning.png)

## Technologies

- Python
- CSV file storage
- Python standard library
- `unittest`
- Git and GitHub

## Getting Started

### Requirements

- Python 3
- Git (for cloning the repository)

No third-party Python packages are required.

### Installation

Clone the repository:

```bash
git clone https://github.com/l-nguyenn/SmartSpent.git
cd SmartSpent
```

### Running the Application

```bash
python3 smartspent.py
```

## Testing
SmartSpent includes automated unit and integration tests to verify expense data validation and application error handling.

Run the test suite from the project directory:

```bash
python3 -m unittest discover -s tests -v
```

## CSV Date Format

SmartSpent stores expense dates in ISO 8601 format (`YYYY-MM-DD`) while accepting and displaying dates in `MM/DD/YYYY` format.

### Migrating Existing Data

If you are upgrading from an earlier version of SmartSpent:

1. Back up your `expenses.csv` file.
2. Convert all dates in the `date` column from `MM/DD/YYYY` to `YYYY-MM-DD`.
3. Save the CSV file and restart SmartSpent.

For example, `12/07/2026` becomes `2026-12-07`.

SmartSpent validates stored dates and rejects invalid or unsupported date formats. Automatic migration is not currently supported.

## Data Storage
SmartSpent stores financial data locally using the following files:

- `expenses.csv` - expense records.
- `budget.txt` - monthly budget information.

These files are excluded from version control through `.gitignore` to prevent accidental publication of personal financial data.

## Known Limitations
- Existing expenses cannot yet be edited or deleted.
- Recurring expenses are identified by their descriptions rather than unique identifiers.
- The application currently uses local file storage.

## Project Status

SmartSpent is under active development. I am currently focused on improving application reliability, code organization, and automated test coverage.

For previous updates and bug fixes, see the [Releases](https://github.com/l-nguyenn/SmartSpent/releases) page.

## Future Improvements

- [ ] Improve recurring expense management.
- [ ] Add expense editing and deletion.
- [ ] Improve code organization and maintainability.
- [ ] Expand automated test coverage.
- [ ] Automate testing with GitHub Actions.
- [ ] Integrate a relational database.
- [ ] Develop a web-based interface.

My long-term goal is to evolve SmartSpent into a full-stack personal finance application.
