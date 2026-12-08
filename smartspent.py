"""
SmartSpent
@author: Leon Nguyen
@version: v1.0.1
Date: 10/06/2026
"""

# ---Imports---
import csv
import os
import math
from datetime import datetime

# ---Global constants---
FILE_NAME = 'expenses.csv'
FIELDNAMES = ['date', 'amount', 'category', 'description', 'recurring']
CATEGORIES = ['Food', 'Rent', 'Entertainment', 'Transportation', 'Bills', 'Others']

# ---Custom exception classes---
class ExpenseDataError(ValueError):
    """Raised when stored expense data is invalid"""
    pass


# ---Application functions---
# ---Load Expense---

def load_expenses():
    """Load expenses from CSV file. Returns a list of expense dictionaries."""
    if not os.path.exists(FILE_NAME):
        return [] # Return empty list if no file has been created

    expenses = []
    with open(FILE_NAME, 'r', newline='') as file:
        reader = csv.DictReader(file) # Read CSV data into dictionaries, using the first row as fieldnames

        if reader.fieldnames is None:
            raise ExpenseDataError("CSV file is missing column headers.")

        if not set(FIELDNAMES).issubset(reader.fieldnames):
            raise ExpenseDataError("CSV file is missing required columns.")

        for row in reader:
            try:
                amount = float(row['amount'])
            except (ValueError, TypeError):
                raise ExpenseDataError(f"CSV line {reader.line_num}: Invalid monetary amount.")

            if amount <= 0 or not math.isfinite(amount):
                raise ExpenseDataError(f"CSV line {reader.line_num}: Expense amount must be a finite, positive number.")

            row['amount'] = amount

            expenses.append(row)
    return expenses

# ---Save Expenses---

def save_expenses(expenses):
    """Save the full list of expenses to the CVS file."""
    with open(FILE_NAME, 'w', newline = '') as file: # Open and close file automatically. newline prevents Python from adding extra lines.
        writer = csv.DictWriter(file, fieldnames = FIELDNAMES) # Write dictionaries to CSV, using the keys as fieldnames
        writer.writeheader() # Write the column names on the first row. Help lines everything up correctly.
        writer.writerows(expenses) # Write all expense entries

# ---Add Expense---

def add_expense():
    print('\n--- Add New Expense ---')

    # ---Amount---
    amount_input = input('Enter amount: $')
    # Check input for valid number, keep looping if input is invalid or zero/negative
    while not amount_input.replace('.', '', 1).isdigit() or float(amount_input) <= 0:
        print('Please enter a valid number, for example: 12.50')
        amount_input = input('Enter amount: $')
    amount = float(amount_input)

    # ---Categories---
    print('\nCategories:')

    for i in range(len(CATEGORIES)):
        print(f' {i+1}. {CATEGORIES[i]}')

    category_input = input('Chose a category (1-6): ')
    # Check input for valid number, keep looping if input is not in the CATEGORIES list
    while not category_input.isdigit() or int(category_input) < 1 or int(category_input) > int(len(CATEGORIES)):
        print('Please enter a number between 1 and 6.')
        category_input = input('Chose a category (1-6): ')
    category = CATEGORIES[int(category_input)-1]

    # ---Description---
    description = input('Enter a description (e.g. Taco Bell): ').strip() # Remove any accidental white space before and after of user's input
    if description == '':
        description = 'No description.'

    # ---Date---
    today = datetime.today().strftime('%m/%d/%Y')
    while True:
        date_input = input(f'Enter date (MM/DD/YYYY) or press Enter for today\'s date ({today}): ').strip() # Remove any accidental white space before and after of user's input
        if date_input == '':
            date = today
            break
        try:
            # Force the format MM/DD/YYYY
            if len(date_input) != 10:
                raise ValueError #This will push the code to 'except'
            datetime.strptime(date_input, '%m/%d/%Y') #Check if input is a real date
            date = date_input
            break
        except ValueError:
            print('Invalid format. Please use MM/DD/YYYY (e.g., 01/01/2026).')

    # ---Recurring---
    recurring_input = input('Is this a recurring expense? (yes/no): ').lower().strip() # Remove any accidental white space from user's input
    while recurring_input != 'yes' and recurring_input != 'no':
        print('Please enter yes or no.')
        recurring_input = input('Is this a recurring expense? (yes/no): ').lower().strip()
    recurring = recurring_input

    # ---Create and save the recurring expense
    expense = {
        'date': date,
        'amount': amount,
        'category': category,
        'description': description,
        'recurring': recurring
    }

    expenses = load_expenses() # Load what is already in the file
    expenses.append(expense) # Add the new entry to the list
    save_expenses(expenses) # Overwrite the file with the updated list

    print(f'\nExpense added: ${amount:.2f} for {category} on {date}.')
    if recurring == 'yes':
        print('This expense will automatically repeat each month.')

def load_recurring():
    '''Finds all recurring expenses and auto-logs them if not already entered this month.'''
    expenses = load_expenses()

    if len(expenses) == 0: # If no expenses, return nothing
        return

    current_month = datetime.today().strftime('%m/%Y')

    # Get all recurring entries
    recurring_expenses = []
    for expense in expenses:
        if expense['recurring'] == 'yes':
            recurring_expenses.append(expense)

    if len(recurring_expenses) == 0: # If no recurring expenses, return nothing
        return

    # Find recurring expenses already logged this month
    already_logged = []
    for expense in expenses:
        expense_month = expense['date'][0:2] + '/' + expense['date'][6:10] #Filter by current month
        if expense_month == current_month:
            already_logged.append(expense['description'])

    # Auto-log any recurring expenses not yet recorded this month
    new_entries = []
    for expense in recurring_expenses:
        if expense['description'] not in already_logged:
            new_entry = {
                'date': current_month[0:2] + '/01/' + current_month[3:7], #Log on the 1st of the month
                'amount': expense['amount'],
                'category': expense['category'],
                'description': expense['description'],
                'recurring': 'yes'
            }
            new_entries.append(new_entry)
            already_logged.append(new_entry['description'])
            print('Auto-logged recurring expense: ' + expense['description'] + ' $' + str(expense['amount']))

    if len(new_entries) > 0:
        expenses = expenses + new_entries
        save_expenses(expenses)
    else:
        print('No new recurring expense to log for this month.')

def view_recurring():
    """Display all expenses marked as recurring"""
    expenses = load_expenses()

    print('\n--- Recurring Expenses ---')
    found_recurring = False
    seen = []
    for expense in expenses:
        if expense['recurring'] == 'yes' and expense['description'] not in seen:
            print(' ' + expense['description']  + ' | $' + str(expense['amount']))
            seen.append(expense['description'])
            found_recurring = True

    if not found_recurring:
        print('No recurring expenses found.')

# ---Budget---

BUDGET_FILE = 'budget.txt'

def set_budget():
    """Allows the user to set a monthly spending limit."""
    print('\n--- Set Monthly Budget ---')

    budget_input = input('Please enter your monthly budget limit: $').replace(' ', '')
    while not budget_input.replace('.', '', 1).isdigit() or float(budget_input) <= 0:
        print('Please enter a valid number, for example: 1250.00')
        budget_input = input('Please enter your monthly budget limit: $').replace(' ', '')
    budget = float(budget_input)

    with open(BUDGET_FILE, 'w') as file:
        file.write(str(budget))

    print('Budget set to: $' + str(budget) + ' per month.')

def load_budget():
    """Load the saved budget limit from budget.txt"""
    if not os.path.exists(BUDGET_FILE):
        return None # No budget file exists yet

    with open(BUDGET_FILE, 'r') as file:
        budget_content = file.read().strip() # Read and remove any whitespace

    if budget_content == '': # File exists but is empty
        return None

    return float(budget_content)

def check_budget():
    """Compared current month spending against the budget limit"""
    expenses = load_expenses()
    current_month = datetime.today().strftime("%m/%Y")

    budget = load_budget()

    if budget is None:
        print('No budget set yet. Please use the Set Budget (3) option first.')
        return

    # Add up all expenses for the current month
    total_expenses = 0
    for budget_expense in expenses:
        expense_month = budget_expense['date'][0:2] + '/' + budget_expense['date'][6:10] #Filter by current month
        if expense_month == current_month:
            total_expenses = total_expenses + budget_expense['amount']

    # Calculate how much is remaining
    remaining_budget = budget - total_expenses

    print('\n--- Budget Report ---')
    print('Monthly Budget: $' + str(round(budget, 2)))
    print('Total Spent: $' + str(round(total_expenses, 2)))
    print('Remaining Budget: $' + str(round(remaining_budget, 2)))
    print('')

    # Alert logic
    if total_expenses > budget:
        budget_over = total_expenses - budget
        print('WARNING: You have exceeded your budget by $' + str(round(budget_over, 2)) + '.')
    elif total_expenses >= budget * 0.9:
        print('WARNING: You are within 10% of your budget limit.')
    else:
        print('You are within your budget.')

# ---Summary---

def show_summary():
    """Generates a report showing spending percentage per category for the current month."""
    expenses = load_expenses()

    # Check if list is empty
    if len(expenses) == 0:
        print('No expenses found.')
        return

    current_month = datetime.today().strftime('%m/%Y')

    # Filter expenses for the current month
    monthly_expenses = []
    for exp in expenses:
        expense_month = exp['date'][0:2] + '/' + exp['date'][6:10]
        if expense_month == current_month:
            monthly_expenses.append(exp)

    # Check if current month has a summary
    if len(monthly_expenses) == 0:
        print('No expenses found for ' + current_month + '.')
        return

    # Add up total spending for the month
    monthly_totals = 0
    for exp in monthly_expenses:
        monthly_totals = monthly_totals + exp['amount']

    # Add up spending per category
    category_totals = {}
    for exp in monthly_expenses:
        category = exp['category']
        if category not in category_totals:
            category_totals[category] = 0
        category_totals[category] = category_totals[category] + exp['amount']

    # Print summary report
    print('\n--- Spending Summary for ' + current_month + ' ---')
    print('Total spent: $' +str(round(monthly_totals, 2)))
    print('')
    print('Category Breakdown:')
    print('---------------------')

    for category in category_totals:
        category_amount = category_totals[category]
        percentage = (category_amount / monthly_totals) * 100
        print(category + ': $' + str(round(category_amount, 2)) +' (' + str(round(percentage, 2)) + '%)')

    print('---------------------')

# ---View All Expense---
def view_all_expenses():
    # Load expenses
    all_expenses = load_expenses()

    # check if list is empty
    if len(all_expenses) == 0:
        print('Your expense list is empty.')
        return

    # display each expense with a number beginning at 1
    for index, expense in enumerate(all_expenses, start=1):
        print(f'\nExpense #{index}')
        print(f"Date: {expense['date']}")
        print(f"Amount: ${expense['amount']:.2f}")
        print(f"Category: {expense['category']}")
        print(f"Description: {expense['description']}")
        print(f"Recurring: {expense['recurring']}")

    print('---------------------')

# ---Main function---

def report_expense_error(error: ExpenseDataError) -> None:
    """Display an expense data error and correction instructions."""
    print(
        f"\nError: {error}\n"
        "Please correct expenses.csv before restarting SmartSpent."
    )
# ---Main Menu---
def main():
    """Main menu loop for the program"""

    # Auto-log recurring expenses when program starts
    try:
        load_recurring()
    except ExpenseDataError as error:
        report_expense_error(error)
        return

    while True:
        print('\n=========================')
        print('       SmartSpent        ')
        print('=========================')
        print('1. Add Expense')
        print('2. View Spending Summary')
        print('3. Set Budget')
        print('4. Check Budget')
        print('5. View Recurring Expenses')
        print('6. View All Expenses')
        print('7. Exit')
        print('=========================')

        menu_choice = input('Please choose an option (1-7): ').replace(' ', '')

        while not menu_choice.isdigit() or int(menu_choice) < 1 or int(menu_choice) > 7:
            print('Invalid option. Please enter a number between 1 and 7.')
            menu_choice = input('Please choose an option (1-7): ').strip()

        menu_choice = int(menu_choice)

        try:
            if menu_choice == 1:
                add_expense()
            elif menu_choice == 2:
                show_summary()
            elif menu_choice == 3:
                set_budget()
            elif menu_choice == 4:
                check_budget()
            elif menu_choice == 5:
                view_recurring()
            elif menu_choice == 6:
                view_all_expenses()
            elif menu_choice == 7:
                print('Thank you for using SmartSpent. Goodbye!')
                break
        except ExpenseDataError as error:
            report_expense_error(error)
            return

# ---Test---
if __name__ == '__main__':
    main()

# --- END OF FINAL PROJECT ---








# Ideas for future features:
# User profiles
# Options to delete all entries
# Include incomes/savings


# ---Clear Entries---
# def clear_entries():
# Delete all expenses from the CSV file after user confirmation.
# 1. Ask for confirmation
# confirm = input('\nWARNING: This option will delete ALL expenses. Do you want to continue? (yes/no): ').lower().strip()

# if confirm == 'yes':
#   if os.path.exists(FILE_NAME):
#       with open(FILE_NAME, 'w', newline = '') as file: # Clear CSV by open file in 'w' mode and write the header only
#           writer = csv.DictWriter(file, fieldnames = FIELDNAMES)
#           writer.writeheader()
#       print('All expenses have been cleared successfully.')
#   else:
#       print('No expense file found. Nothing to clear.')
# else:
#   print('Action cancelled. Your data is safe.')