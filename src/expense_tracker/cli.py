"""Interactive command-line interface for the expense tracker."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from expense_tracker.db import ExpenseDB

MENU = """
========================================
        EXPENSE TRACKER
========================================
1. Add expense
2. View all expenses
3. View expenses by category
4. Show category totals
5. Delete an expense
6. Export to CSV
7. Exit
----------------------------------------
"""


def prompt_float(message: str) -> float:
    while True:
        raw = input(message).strip()
        try:
            value = float(raw)
            if value <= 0:
                print("  Amount must be greater than 0.")
                continue
            return value
        except ValueError:
            print("  Please enter a valid number.")


def prompt_nonempty(message: str) -> str:
    while True:
        value = input(message).strip()
        if value:
            return value
        print("  This field can't be empty.")


def add_expense_flow(db: ExpenseDB) -> None:
    print("\n-- Add Expense --")
    amount = prompt_float("Amount: ")
    category = prompt_nonempty("Category (e.g. food, rent, transport): ")
    description = input("Description (optional): ").strip()
    expense_date = input("Date (YYYY-MM-DD, blank = today): ").strip() or None
    expense_id = db.add_expense(amount, category, description, expense_date)
    print(f"  Added expense #{expense_id}.")


def view_all_flow(db: ExpenseDB) -> None:
    print("\n-- All Expenses --")
    expenses = db.list_expenses()
    _print_expenses(expenses)


def view_by_category_flow(db: ExpenseDB) -> None:
    category = prompt_nonempty("\nCategory to filter by: ")
    expenses = db.list_expenses(category=category)
    print(f"\n-- Expenses in '{category}' --")
    _print_expenses(expenses)


def totals_flow(db: ExpenseDB) -> None:
    print("\n-- Totals by Category --")
    totals = db.total_by_category()
    if not totals:
        print("  No expenses recorded yet.")
        return
    for category, total in totals.items():
        print(f"  {category:<20} {total:>10.2f}")
    print(f"  {'TOTAL':<20} {db.total_amount():>10.2f}")


def delete_flow(db: ExpenseDB) -> None:
    view_all_flow(db)
    raw = input("\nID of expense to delete (blank to cancel): ").strip()
    if not raw:
        return
    try:
        expense_id = int(raw)
    except ValueError:
        print("  Invalid id.")
        return
    if db.delete_expense(expense_id):
        print(f"  Deleted expense #{expense_id}.")
    else:
        print(f"  No expense found with id {expense_id}.")


def export_csv_flow(db: ExpenseDB) -> None:
    expenses = db.list_expenses()
    if not expenses:
        print("  No expenses to export.")
        return
    default_path = "expenses_export.csv"
    raw = input(f"Export path (blank = ./{default_path}): ").strip()
    out_path = Path(raw or default_path)
    with out_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "date", "category", "amount", "description"])
        for e in expenses:
            writer.writerow([e.id, e.date, e.category, e.amount, e.description])
    print(f"  Exported {len(expenses)} expenses to {out_path.resolve()}")


def _print_expenses(expenses) -> None:
    if not expenses:
        print("  No expenses found.")
        return
    print(f"  {'ID':<5}{'Date':<12}{'Category':<15}{'Amount':>10}  Description")
    print("  " + "-" * 60)
    for e in expenses:
        print(
            f"  {e.id:<5}{e.date:<12}{e.category:<15}{e.amount:>10.2f}  "
            f"{e.description}"
        )


ACTIONS = {
    "1": add_expense_flow,
    "2": view_all_flow,
    "3": view_by_category_flow,
    "4": totals_flow,
    "5": delete_flow,
    "6": export_csv_flow,
}


def run() -> None:
    """Entry point: run the interactive menu loop."""
    with ExpenseDB() as db:
        print(f"Using database: {db.db_path}")
        while True:
            print(MENU)
            choice = input("Choose an option (1-7): ").strip()
            if choice == "7":
                print("Goodbye!")
                break
            action = ACTIONS.get(choice)
            if action is None:
                print("  Invalid option, try again.")
                continue
            try:
                action(db)
            except Exception as exc:  # keep the menu alive on bad input
                print(f"  Error: {exc}")


def main() -> None:
    try:
        run()
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
