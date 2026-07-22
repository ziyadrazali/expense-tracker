"""Tests for expense_tracker.db.ExpenseDB."""

import pytest

from expense_tracker.db import ExpenseDB


@pytest.fixture
def db():
    """A fresh in-memory database for each test."""
    database = ExpenseDB(db_path=":memory:")
    yield database
    database.close()


def test_add_expense_returns_id(db):
    expense_id = db.add_expense(amount=25.5, category="food", description="lunch")
    assert expense_id == 1


def test_add_expense_rejects_non_positive_amount(db):
    with pytest.raises(ValueError):
        db.add_expense(amount=0, category="food")
    with pytest.raises(ValueError):
        db.add_expense(amount=-10, category="food")


def test_add_expense_defaults_date_to_today(db):
    from datetime import date

    expense_id = db.add_expense(amount=10, category="misc")
    expenses = db.list_expenses()
    assert expenses[0].date == date.today().isoformat()
    assert expenses[0].id == expense_id


def test_list_expenses_empty_by_default(db):
    assert db.list_expenses() == []


def test_list_expenses_orders_by_date_desc(db):
    db.add_expense(10, "food", expense_date="2026-01-01")
    db.add_expense(20, "food", expense_date="2026-06-01")
    expenses = db.list_expenses()
    assert [e.date for e in expenses] == ["2026-06-01", "2026-01-01"]


def test_list_expenses_filters_by_category(db):
    db.add_expense(10, "food")
    db.add_expense(20, "transport")
    food_expenses = db.list_expenses(category="food")
    assert len(food_expenses) == 1
    assert food_expenses[0].category == "food"


def test_delete_expense_removes_row(db):
    expense_id = db.add_expense(10, "food")
    assert db.delete_expense(expense_id) is True
    assert db.list_expenses() == []


def test_delete_expense_returns_false_when_missing(db):
    assert db.delete_expense(999) is False


def test_total_by_category(db):
    db.add_expense(10, "food")
    db.add_expense(5, "food")
    db.add_expense(20, "transport")
    totals = db.total_by_category()
    assert totals == {"food": 15, "transport": 20}


def test_total_amount(db):
    db.add_expense(10, "food")
    db.add_expense(20, "transport")
    assert db.total_amount() == 30


def test_total_amount_zero_when_empty(db):
    assert db.total_amount() == 0
